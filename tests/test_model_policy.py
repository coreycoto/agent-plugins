import tomllib

import pytest
from render_model_policy import ROOT, render


def test_committed_routing_matches_policy():
    policy = tomllib.loads((ROOT / "config/model-policy.toml").read_text())
    assert render(ROOT, policy) == {}


def test_only_routing_changes_and_coverage_is_exact(tmp_path):
    role = tmp_path / "plugins/example/com.openai/agents/sample.toml"
    role.parent.mkdir(parents=True)
    role.write_text('name = "sample"\nmodel = "old"\nmodel_reasoning_effort = "medium"\n'
                    'sandbox_mode = "read-only"\ndeveloper_instructions = "Keep this"\n')
    policy = {"models": {"test": "gpt-example"}, "profiles": {"x": {"model": "test", "effort": "high"}}}
    bindings = tmp_path / "config/role-profiles.toml"
    bindings.parent.mkdir()
    bindings.write_text('sample = "x"\n')
    changed = render(tmp_path, policy)[role]
    assert changed == role.read_text().replace('"old"', '"gpt-example"').replace('"medium"', '"high"')
    role.write_text(changed)
    assert render(tmp_path, policy) == {}
    for text in ('other = "x"', 'sample = "x"\nextra = "x"'):
        bindings.write_text(text)
        with pytest.raises(ValueError):
            render(tmp_path, policy)
