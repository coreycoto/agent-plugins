from __future__ import annotations

import io
import json
import os
import subprocess
import tarfile
from pathlib import Path

import pytest
from build_codex_package import (
    REPOSITORY,
    distribution_projection,
    distribution_settings,
    package_metadata,
    projection,
    source_files,
    tree_matches,
    write_generated,
)

# Accepted owned catalog, independent of the package manifests and builder discovery.
OWNED_SKILLS = {
    "product-development": {
        "manage-codex-agents", "phased-refactor", "engineering-workflow", "understand-codebase",
        "diagnose-problem", "design-change", "implement-change", "review-code", "test-behavior",
        "verify-product", "maintain-verification", "prototype-decision", "improve-performance",
        "model-domain", "capture-solution", "refresh-solutions",
        "check-protocol", "rehearse-migration", "assess-data-quality",
    },
    "project-management": {
        "manage-codex-agents", "backlog-planning", "delivery-lifecycle", "intake",
        "project-governance", "publish-change", "quarter-planning", "relationship-management",
        "review-closeout", "handoff-work",
    },
    "product-management": {
        "product-discovery", "product-prioritization", "product-requirements", "product-experiments",
    },
    "communication": {"agent-communication", "edit-prose", "write-prose"},
    "design": {
        "design-experience", "design-interface", "review-design", "design-system",
        "information-design", "accessibility-review",
    },
}


def test_owned_catalog_and_attribution_survive_every_distribution() -> None:
    assert sum(len(names) for names in OWNED_SKILLS.values()) == 42
    distributions = distribution_projection()
    for plugin, expected in OWNED_SKILLS.items():
        source = REPOSITORY / "plugins" / plugin
        authored = {path.parent.name for path in (source / "skills").glob("*/SKILL.md")}
        assert authored == expected
        assert not (source / "skills-lock.json").exists()
        for format in ("portable", "codex"):
            prefix = f"{format}/plugins/{plugin}/"
            packaged = {name.removeprefix(prefix): content for name, content in distributions.items()
                        if name.startswith(prefix)}
            actual = {Path(name).parent.name for name in packaged
                      if name.startswith("skills/") and name.endswith("/SKILL.md")}
            assert actual == expected
            assert "skills/_shared/references/upstream-lineage.json" in packaged
            assert "THIRD_PARTY_NOTICES.md" in packaged
            for path in (source / "skills").rglob("*"):
                if path.is_file():
                    assert packaged[path.relative_to(source).as_posix()] == path.read_bytes()
        archive_name = next(name for name in distributions
                            if name.startswith(f"npm/coreycoto-agent-plugin-{plugin}-"))
        with tarfile.open(fileobj=io.BytesIO(distributions[archive_name]), mode="r:gz") as archive:
            actual = {Path(name).parent.name for name in archive.getnames()
                      if name.startswith("package/skills/") and name.endswith("/SKILL.md")}
            assert actual == expected
            for path in (source / "skills").rglob("*"):
                if path.is_file():
                    assert archive.extractfile("package/" + path.relative_to(source).as_posix()).read() == path.read_bytes()
            for path in (source / "licenses").glob("*"):
                if path.is_file():
                    assert archive.extractfile("package/" + path.relative_to(source).as_posix()).read() == path.read_bytes()


def test_builds_are_reproducible_without_changing_authored_plugins(tmp_path: Path) -> None:
    before = {root.name: source_files(root) for root in (REPOSITORY / "plugins").iterdir()}
    first, second = tmp_path / "first", tmp_path / "second"
    files = distribution_projection()
    write_generated(first, files)
    write_generated(second, distribution_projection())
    assert tree_matches(first, files) and tree_matches(second, files)
    assert before == {root.name: source_files(root) for root in (REPOSITORY / "plugins").iterdir()}
    assert not any("codex-package/" in name for name in files)
    catalog = json.loads(files["codex/.agents/plugins/marketplace.json"])
    assert {entry["name"] for entry in catalog["plugins"]} == set(before)
    assert all(entry["source"] == {"source": "local", "path": "./plugins/" + entry["name"]}
               for entry in catalog["plugins"])
    # A changed or extra archive cannot pass candidate verification.
    archive = next(first.glob("npm/*.tgz"))
    archive.write_bytes(archive.read_bytes() + b"tampered")
    assert not tree_matches(first, files)


def test_design_selects_only_its_own_skills_without_integration_setup() -> None:
    files = distribution_projection(plugin="design")
    for format in ("portable", "codex"):
        catalog = json.loads(files[f"{format}/.agents/plugins/marketplace.json"])
        assert [entry["name"] for entry in catalog["plugins"]] == ["design"]
        prefix = f"{format}/plugins/design/"
        packaged = {path.removeprefix(prefix) for path in files if path.startswith(prefix)}
        assert not ({"mcp.json", ".mcp.json", "skills-lock.json"} & packaged)
        assert all(not path.startswith("com.openai/") for path in packaged)
        metadata = json.loads(files[prefix + "package.json"])
        assert not metadata.get("dependencies")


@pytest.mark.parametrize("skill", sorted(OWNED_SKILLS["design"]))
def test_design_evaluations_stage_declared_inputs_and_routing_cases(skill: str) -> None:
    suite = REPOSITORY / "evals/owned-workflows" / skill
    tasks = json.loads((suite / "evals.json").read_text())
    routing = json.loads((suite / "trigger_queries.json").read_text())
    assert tasks["skill_name"] == routing["skill_name"] == f"design:{skill}"
    assert {(case["split"], case["should_trigger"]) for case in routing["queries"]} == {
        (split, selected) for split in ("train", "validation") for selected in (True, False)
    }
    for case in tasks["evals"] + routing["queries"]:
        for entry in case["workspace_files"]:
            fixture = (suite / entry["source"]).resolve(strict=True)
            assert fixture.is_relative_to(suite / "fixtures") and fixture.is_file()
            destination = Path(entry["path"])
            assert not destination.is_absolute() and ".." not in destination.parts


def test_archive_contains_complete_native_package_and_independent_owned_roles() -> None:
    files = distribution_projection()
    for name in ("product-development", "project-management"):
        version = package_metadata(REPOSITORY / "plugins" / name)["version"]
        payload = files[f"npm/coreycoto-agent-plugin-{name}-{version}.tgz"]
        with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as archive:
            members = archive.getmembers()
            assert all(member.isfile() and member.name.startswith("package/") for member in members)
            assert not any(member.name == "package/plugin.json" for member in members)
            assert "package/.codex-plugin/plugin.json" in archive.getnames()
            assert "package/.mcp.json" in archive.getnames()
            catalog = json.load(archive.extractfile("package/com.openai/agents/catalog.json"))
            names = {role["file"] for role in catalog["roles"]}
            bundled = {member.name.removeprefix("package/com.openai/agents/") for member in members
                       if member.name.startswith("package/com.openai/agents/") and member.name.endswith(".toml")}
            assert names == bundled
            for role in catalog["roles"]:
                assert archive.extractfile("package/com.openai/agents/" + role["file"]).read() == (
                    REPOSITORY / "plugins" / name / "com.openai/agents" / role["file"]).read_bytes()
            for module in ("manager.py", "hook.py", "server.py", "workflow.py", "workflow_hook.py"):
                assert archive.extractfile("package/com.openai/codex_agents/" + module).read() == (
                    REPOSITORY / "adapters/codex_agents" / module).read_bytes()


@pytest.mark.parametrize("plugin", sorted(OWNED_SKILLS))
def test_real_npm_pack_preserves_hidden_manifests_and_all_bundle_files(tmp_path: Path, plugin: str) -> None:
    package = tmp_path / "plugin"
    files = projection(REPOSITORY / "plugins" / plugin)
    write_generated(package, files)
    output = tmp_path / "packed"
    output.mkdir()
    result = subprocess.run(["npm", "pack", "--ignore-scripts", "--json", "--pack-destination", str(output), str(package)],
                            env={**os.environ, "npm_config_cache": str(tmp_path / "npm-cache")},
                            capture_output=True, text=True, check=True)
    metadata = json.loads(result.stdout)[0]
    assert metadata["name"] == f"@coreycoto/agent-plugin-{plugin}"
    with tarfile.open(output / metadata["filename"], "r:gz") as archive:
        assert set(archive.getnames()) == {"package/" + name for name in files}
        for name, expected in files.items():
            assert archive.extractfile("package/" + name).read() == expected


def test_generated_output_rejects_symlinks_and_unrelated_files(tmp_path: Path) -> None:
    target = tmp_path / "unrelated"
    target.mkdir()
    unrelated = target / "keep.txt"
    unrelated.write_text("preserve")
    with pytest.raises(ValueError, match="Unexpected generated file"):
        write_generated(target, {"package.json": b"{}"})
    link = tmp_path / "link"
    link.symlink_to(target, target_is_directory=True)
    with pytest.raises(ValueError, match="symlinked"):
        write_generated(link, {"package.json": b"{}"})
    assert unrelated.read_text() == "preserve"
    assert not (target / "package.json").exists()


def test_source_symlinks_and_returned_generated_files_are_rejected(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    root_link = tmp_path / "root-link"
    root_link.symlink_to(source, target_is_directory=True)
    with pytest.raises(ValueError, match="symlink"):
        source_files(root_link)
    outside = tmp_path / "outside"
    outside.write_text("not a build input")
    (source / "link").symlink_to(outside)
    with pytest.raises(ValueError, match="symlink"):
        source_files(source)
    (source / "link").unlink()
    runtime = source / "com.openai/codex_agents"
    runtime.mkdir(parents=True)
    (runtime / "manager.py").write_text("duplicate")
    with pytest.raises(ValueError, match="Remove generated"):
        source_files(source)


@pytest.mark.parametrize("visibility,access", [("private", "restricted"), ("public", "public")])
def test_distribution_cannot_target_npmjs(tmp_path: Path, visibility: str, access: str) -> None:
    config = tmp_path / ".agents/plugins/distribution.json"
    config.parent.mkdir(parents=True)
    config.write_text(json.dumps({"schemaVersion": 1, "visibility": visibility,
                                  "access": access, "registry": "https://registry.npmjs.org"}))
    with pytest.raises(ValueError, match="Use GitHub Packages"):
        distribution_settings(tmp_path)


@pytest.mark.parametrize("output", ["plugins/product-development", "dist/../plugins/product-development"])
def test_cli_cannot_write_distributions_into_authored_source(output: str) -> None:
    result = subprocess.run(["python3", str(REPOSITORY / "scripts/build_codex_package.py"),
                             "--output", str(REPOSITORY / output)],
                            capture_output=True, text=True)
    assert result.returncode == 1 and "ignored dist directory" in result.stderr
