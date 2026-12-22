# Contributing

Use Python 3.13+, uv and Node.js for catalog author checks:

```sh
uv sync --locked --group dev
uv run --locked python scripts/validate_agent_plugins.py
uv run --locked python scripts/build_codex_package.py
uv run --locked python scripts/build_codex_package.py --check
uv run --locked python scripts/verify_skill_dependencies.py
uv run --locked ruff check adapters scripts tests evals/owned-workflows evals/release-safeguards plugins/product-development/skills/maintain-verification/scripts
uv run --locked pytest
```

Edit the shared runtime in `adapters/codex_agents/` and each plugin's authored
roles, skills and manifests in `plugins/<name>/`. The builder creates complete
portable and Codex marketplaces plus npm archives in ignored
`dist/plugin-packages/`. It never writes runtime copies or distributions into
plugin source. CI verifies the builds and retains candidate artifacts.
Codex 0.160.0's compatibility manifest is confined to the built Codex artifact.
For local testing, add `dist/plugin-packages/codex` with the native marketplace
command; the Git catalog uses exact npm versions after an authorized release.
GitHub Packages publication is a separate promotion gate, including repository
permissions, package-version availability and observed package visibility. Build and test never publish packages.

Use the [installation diagnostic and local trial recipe](docs/owned-workflows.md#read-only-installation-diagnostic)
to compare explicit candidate/cache and discovery roots without installing or
changing client configuration. Run it with `python -B`; file matches and native
inventory alone do not prove active-session discovery or reload.

With Codex installed, run `uv run --locked python scripts/smoke_codex_agents.py`
for an optional native check. It uses temporary homes and repositories to test
hook discovery, connected workflow tools and command-hook envelopes across the four
plugins with workflow hooks. It also tests rich-form decline/accept/upgrade in both scopes for
the two plugins that own agents, and makes zero inference requests. Native event
delivery, desktop rendering and live role selection remain separate checks after
reviewed consumer activation.

`uv run --locked python scripts/smoke_npm_plugin.py --archive <built-npm-tgz>`
qualifies Codex's native npm materialization, skills-only package contents or
role setup in both scopes using
an isolated local registry fixture. It does not test registry access or change
the actual user's configuration. Real `npm pack --ignore-scripts` is also tested
for hidden manifest and complete asset preservation. See
[the native source contract](https://developers.openai.com/plugins/build/plugins#marketplace-metadata).

For committed CI/cloud role projections, use the offline
`scripts/render_codex_agents.py` author helper from the exact clean source pin.
It reads project overlays, preserves shared model routing, and supports legacy
role aliases without duplicating authored role definitions. Render into an empty
review directory; `--check` verifies already committed outputs. See
[agent adoption](plugins/product-development/com.openai/agents/ADOPTION.md).

These checks validate portable manifests, skill frontmatter, package containment
local reference integrity, source lineage and optional legacy dependency locks. Python helpers live in `scripts/author_checks`
and are used only by authors; they are not an installable workflow SDK or CLI.

Current packages have no upstream runtime skill dependencies. The smoke command
is offline by default. For an explicitly selected historical package that still
declares a lock, `--restore` opts into Skills CLI 1.7.0 network restoration and
compares source revisions, paths and content hashes:

```sh
uv run --locked python scripts/smoke_skill_dependencies.py --restore
```

Keep packaged source lineage pins and notices intact. Preserve independent plugin selection and
portable client boundaries. Put GitHub execution contracts and their tests in
gh-steward, and keep consumer policy out of this catalog. A release requires a
clean reviewed revision, matching package versions and fresh acquisition proof.

## Standard update workflow

A request to update Agent Plugins normally continues through a verified release
and an open version-update PR in the dotfiles repository. A user may
narrow the endpoint, such as assessment, source preparation or PR readiness.
Keep this project policy here rather than adding it to portable plugin skills.

1. Use a current issue, preserve unrelated edits, and implement the change on a
   branch. Prepare the next coordinated version in all public manifests
   and marketplace entries, the changelog and current-version documentation.
2. Run the complete locally runnable CI-selected checks for the final candidate.
   Commit with native Git, push the branch and open a reviewer-facing PR.
3. Verify the pushed SHA, completed hosted CI, unresolved review threads,
   required reviews and mergeability. Repair relevant failures and requalify a
   revised head. Merge only the qualified expected head through the connector,
   then verify the exact merge commit's main CI before publication.
4. Build from clean generated output, preserving earlier candidate artifacts
   separately. Dispatch the publication workflow once for the reviewed main SHA
   and new version. Follow the registry qualification and recovery rules below.
5. Verify all five package identities, public visibility, repository association,
   registry checksums and fresh authenticated acquisition. Publish the annotated
   version tag and GitHub release, then download and compare release assets with
   the exact prepared bytes and SHA-256 digests.
6. In an isolated checkout of the dotfiles repository, read its guidance
   and update the public publisher revision and selected plugin versions to the
   verified release. Preserve other selections and local configuration. Run its
   complete checks and staged secret scan, commit and push, then open a PR and
   verify that PR's CI and merge readiness.
7. Report source PR/merge, release and distribution receipts, and the open
   dotfiles PR separately. Leave dotfiles merge, real-home application, plugin
   installation, trust review and active-session reload to their own requested
   endpoints. Do not infer activation from either source or package publication.

## GitHub Packages release

GitHub Packages (`https://npm.pkg.github.com`) is the sole package registry.
The `npm` source type and archive format do not imply an npmjs.org account or
publication. The builder rejects every other publishing destination.

After exact-source main CI succeeds, explicitly dispatch `Publish Agent Plugins` with
the full reviewed main SHA and new coordinated version. The workflow qualifies
committed inputs and reproducible archives before a separate job receives
`packages: write`. It publishes each package once using `GITHUB_TOKEN`, then
preserves publication, metadata and fresh acquisition receipts. Do not rerun a
failed publication or dispatch the same version again: inspect each package's
actual registry state and retained receipts before a separately reviewed recovery.

Inspect each package's actual repository association and visibility; do not infer
visibility from repository access or the publish command. If a public plugin was
created as private, use its GitHub package settings to make it public. This visibility change is irreversible. Keep
Agent Development private in its separate publisher. A successful publish or
acquisition alone does not qualify public visibility.

GitHub requires authenticated registry reads even for public packages. Native
Codex uses the npm client's registry configuration. For local acquisition, use
an existing GitHub credential authorized for package reads through a private,
registry-scoped temporary npm configuration or the user's existing credential
setup. Never print tokens, put credentials in marketplace URLs or source files,
or request an npmjs.org login. Actions consumers use `GITHUB_TOKEN` when their
repository has package access. See GitHub's
[registry authentication documentation](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-npm-registry).

Retain the exact source SHA, package version, archive digest, observed visibility,
repository association and fresh download verification in the release receipt.
Verify native materialization and fresh-session discovery separately from
publication; a running desktop chat still requires a supported reload.

The reviewed 0.9.1 qualification failure in run `37705082572` has one bounded
recovery path: a fresh dispatch may name that exact run only after the workflow
verifies its failed CI lookup, skipped build and never-started publication job.
It also requires unchanged package inputs from that run's source. Any additional
same-version dispatch or attempted publication restores the normal hold. This
exception cannot authorize retries of an upload or ambiguous publication.

## Role model policy

In `config/model-policy.toml`, use model families such as `luna`, `sol` and
`astra` as keys. Keep versioned IDs in `[models]` and choose the family and
reasoning effort for each workload in `[profiles]`. Each publisher
maps its own role names in `config/role-profiles.toml`. Run
`python scripts/render_model_policy.py --write` and review the TOML diff.
Without `--write` the command checks for drift, as does the test suite.
For another publisher, use this script from its pinned public revision with
`--repo-root PATH`. Published plugins carry their resolved role files and
need no network access to read the policy. Keep instructions, permissions and
sandbox modes in their owning roles. Update the role tables and routing
contract tests when intentionally changing assignments.
