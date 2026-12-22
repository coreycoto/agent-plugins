# Agent Plugins

Select the Agent Plugins you need. Each package has a portable root `plugin.json`
and immediate skill directories under `skills/`. Optional OpenAI client settings
live under `extensions.com.openai` and files under `com.openai/`.

| Plugin | Purpose |
| --- | --- |
| Project Management | Planning, backlog, publishing and delivery |
| Product Development | Implementation, testing, review, debugging and phased refactoring |
| Product Management | Discovery, prioritization and product requirements |
| Communication | Agent collaboration, explanatory prose and editing |
| [Design](plugins/design/README.md) | Journeys, interfaces, rendered critique, design systems, information design and accessibility |

The 0.13.0 source candidate contains 42 public skills across five independently selectable
packages, including 19 Product Development skills. See
[engineering judgment and verification](docs/engineering-judgment.md),
[workflow selection and migration](docs/owned-workflows.md),
[conditional task depth](docs/task-depth.md)
and the [skills-only local trial](docs/owned-workflows.md#skills-only-local-candidate-trial).

Communication and Project Management also provide
[public release writing and draft safeguards](docs/release-safeguards.md), with
an inert command-review template and a bounded enforcement assessment.
The five public package manifests use version 0.13.0. See [release notes](CHANGELOG.md)
for the owned-workflow migration. Plugin versions are separate from manifest
specification 1.0.0. Verify registry availability and installed contents when upgrading.

For Codex, add the `agent-plugins` marketplace from a reviewed revision and select a package.
The catalog pins independently versioned packages hosted only in GitHub Packages
(`https://npm.pkg.github.com`). No npmjs.org account or publication is used.
CI builds those packages;
generated distributions are never committed. Registry releases must exist before
that catalog revision can install them. For local authoring, build once and add
the generated `dist/plugin-packages/codex` marketplace instead. Other clients use
the complete portable bundles under `dist/plugin-packages/portable/plugins/<name>`.
All workflow bodies and their supporting references ship in the selected package.
Upstream repositories are attribution sources, not runtime skill dependencies.
Existing consumer-restored skill copies remain untouched by this source migration.

In Codex, public workflow skills support implicit selection from their descriptions;
you can also name a skill explicitly when you want a particular procedure.
Codex initially exposes names/descriptions and reads the full body when selected.
Public skills either enable `policy.allow_implicit_invocation` or use its enabled
default. A matching task does not prove that selection or body use occurred.
Native roles name an applicable procedure and ask the parent to supply its current
packaged path; role selection alone does not establish skill loading or adherence.
Private Agent Development authoring/experiment skills retain their own explicit
invocation policy. See [OpenAI's skill invocation documentation](https://learn.chatgpt.com/docs/build-skills).

Project Management uses [gh-steward](https://github.com/coreycoto/gh-steward) for
qualified GitHub composition and durable execution. Ordinary GitHub operations
use native `gh` or the client connector. Tool installation, authentication and
task authorization remain separate checks. This catalog distributes skills,
client metadata and author checks. Plugins with custom agents bundle a
local Python Codex onboarding adapter; GitHub workflow execution stays in gh-steward.

Product Development's bundled `SessionStart` hook announces six purpose-specific
Luna, Sol and Astra roles and checks installation/upgrade state. Its native
MCP form offers shared-user or project installation with ownership checks.
Generated files and live session usability are reported separately. See the
[Codex role extension](plugins/product-development/README.md#codex-role-extension)
for requirements, consent, upgrade behavior and restart verification.

Each plugin owns its specialized agents. Product Development owns six engineering
roles; Project Management owns five dependency, documentation, governance,
merge-review and release-preparation roles. Agents are not borrowed across
plugins. The [Project Management routing guide](plugins/project-management/skills/_shared/references/codex-agent-routing.md)
maps legacy helper IDs to its own roles. Repositories retain product policy,
permission profiles and operational/release gates. Agent Development and its
specialized autoresearch agents are owned by a separate private publisher.

The author source in `adapters/codex_agents/` supplies shared installer code,
not shared agent definitions. `scripts/build_codex_package.py` generates the
complete portable/Codex packages and reproducible npm archives into ignored
`dist/plugin-packages/`, and checks their bytes against the source. Codex 0.160's
portable-hook workaround exists only in the built Codex artifact. Plugin catalogs,
namespaces, hooks, consent summaries, install directories
and upgrade state remain independent. A change to one plugin cannot replace
another plugin's owned roles.

Codex workflow hooks can opt into task records that use deterministic evidence
to nominate an installed skill and, for selected routes, an eligible agent
role. See the [workflow hooks guide](docs/workflow-hooks.md) for task setup,
route review, evidence rules, lifecycle semantics and local activation limits.

Codex owns package acquisition through its native `npm` source, the package
format used by GitHub Packages; install scripts are disabled. GitHub registry
reads require GitHub authentication, including for public packages. See
[release and authentication guidance](CONTRIBUTING.md#github-packages-release). Refresh the marketplace to discover new exact package versions, then
use native install/update and Setup. CI and operational automation use immutable
qualified pins. Updating files does not prove that an
already running chat has reloaded them; changed hook definitions require native
client trust review.

Product facts, provider access, project policy and permissions belong in the
task or consumer repository. Installation grants no external mutation authority.
Owned content is MIT licensed. Adapted techniques retain immutable source lineage
and authors' license notices. See [CONTRIBUTING.md](CONTRIBUTING.md) for offline
package checks and explicit legacy compatibility checks.

## Coordinated role upgrades

After updating compatible plugins, open a fresh Codex session. The first eligible
plugin in alphabetical order offers one native form for existing shared roles.
You can also use its Setup action. Review any pending hooks separately. Restart
Codex once after all updates verify. First installs and project roles use
individual Setup. Each plugin retains its own backups. If an update fails,
check the reported plugin before continuing. Completed updates stay in place.
