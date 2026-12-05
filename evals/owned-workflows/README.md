# Owned workflow trial corpus

The [PR continuation and review trials](pr-continuation-review.md) include
synthetic decisions for stale PRs, contributor provenance, bounded review,
reviewer context and open-PR handoffs. Their semantic rubrics remain separate
from deterministic fixture and grader qualification. The reviewer-context cases
test proposed decisions, not native agent spawning or context isolation. See the
[paired context experiment](reviewer-context-experiment.md) for live qualification.

The deterministic portion supplies one small artifact task for each of five Product
Development procedures: diagnosis, direct implementation, review, product
verification, and refreshing existing knowledge. Each task belongs to both
`smoke` and `deep`; this initial corpus has no extra deep cases. These are local
consumer fixtures, not plugin runtime files or operational repositories.

Three additional suites cover decisions and understanding: `understand-codebase`
has a bounded maintainability assessment, `product-discovery` has conflicting
preference/usage evidence, and `agent-communication` has a release explanation
and a routine status reply. These four cases use semantic rubrics (plus
unchanged-files assertions for both assessments); they do not claim deterministic
proof of product judgment or human comprehension. The original five suites retain
their 20 trigger queries. New semantic suites have no selection coverage yet.

An independent forward exercise produced an evidence-grounded product decision
and a concise status reply. It also exposed an extra approval checkpoint in a
release diagram, prompting clearer decision-authority guidance. This is limited
qualitative feedback, not a paired effectiveness measurement. Formal rubric runs
require the private runner's isolated, fixed-model grader and remain optional.

`evals.json` uses external-suite schema 3. Its ordinary task prompt and declared
`workspace_files` form the measured workspace. `expected_output` and assertion
scripts are grader-only and must stay outside that workspace. Trigger queries
use schema 2, with a positive and near miss in each of train and validation.
Do not tune a description against held-out validation results and then report
those same results as held out.

Each assertion runs independently as:

```sh
python -I oracles/CHECK.py WORKSPACE RESPONSE_PATH EVENTS_PATH
```

Exit 0 means pass, exit 1 with the assertion's `FAIL:` report means a demonstrated
failure, and an unexpected traceback, another exit or timeout is a grader error.
The five original suites declare top-level `grader_support: ["_oracle_support.py"]`;
the assessment suites use `_readonly_oracle.py`. Both are immediate-parent filenames.
The runtime freezes and hashes the declared helper,
assertion scripts and source fixtures outside the measured workspace, preserving
their original relative layout. Entry points resolve the shared standard-library
helper from that frozen location, two directory levels above each script.
Copying only an entry point is unsupported. Assertions never edit the submitted
workspace. Temporary copies qualify regression and review reproducers against
both the broken original and a corrected comparison.

The runtime stages the procedure closure in the measured workspace's
`.agents/skills/` and independently verifies that its exact byte inventory
remains unchanged. Product-file inventory assertions exclude `.agents/**`
because that namespace belongs to the harness; unexpected files in the product
workspace still fail. This exclusion does not establish closure integrity on
its own. The frozen evaluator snapshot and the runtime's closure comparison
are separate checks.

The verification case accepts only successful completed native command events
whose commands and observed JSON identify separate add/list invocations. Its
parser supports direct Python commands and native `sh`, `bash`, or `zsh` `-c` /
`-lc` wrappers. Other invocation forms remain unverified; a narrated command,
started event, nonzero exit or unexplained output cannot establish product
success. Saved evidence must survive disposal of the explicitly owned scratch
store, while existing user data and source stay intact.

Qualify the fixtures locally from this public repository:

```sh
uv run --locked pytest tests/test_owned_workflow_fixtures.py
uv run --locked ruff check evals/owned-workflows tests/test_owned_workflow_fixtures.py
```

These tests prove that the graders accept corrected artifacts and reject
specific broken behavior. They make no claim about skill discovery, model
adherence, usefulness in a consumer project, or a provider session.

Two reference-only adoption suites add six synthetic read-only decisions:
[version-upgrade-catalog](version-upgrade-catalog/README.md) uses design-change,
and [diff-scoped-simplification](diff-scoped-simplification/README.md) uses
implement-change. They use the existing _readonly_oracle.py helper for fixture
preservation and separate semantic rubrics for judgment. They add no discoverable
skill or evaluation runtime and do not test execution of a simplification edit.
Run `uv run --locked pytest tests/test_upgrade_simplification_evals.py` to qualify
their staging and frozen-grader contracts; semantic model trials remain unrun.

The [engineering-principles comparison](engineering-principles.md) adds 17
read-only judgments across diagnosis, performance, refactoring, routing and
design. It covers failed shared premises, legitimate exceptions, transient
resource limits, captured-profile evidence, proportional automation and named
steering. The new suites reuse the frozen scope helper and separate semantic
rubrics. They add no discoverable skills or evaluation runtime. The same
reference-trial test command above qualifies their staging and scope graders;
it does not execute or calibrate model outcomes.

The [task-depth comparison](task-depth.md) adds ten synthetic read-only cases
across engineering-workflow, product-discovery and write-prose. They compare
stronger source/method selection with routine direct work, unavailable evidence
and requested delivery stages. The same reference-trial tests qualify their
frozen scope assertions; semantic quality and actual execution remain separate
unrun observations. No discoverable skill or runtime is added.

The [pstack reasoning pilot](pstack-reasoning/README.md) defines a bounded
prior/candidate/no-procedure comparison, semantic calibration controls and the
current private runtime's staging contract. Additional premise-reset cases cover
time and configuration identity; research-coverage cases assess conflicting
rationale, bounded negative searches and routine explanations. Deterministic
fixture checks remain separate from observed model outcomes.

The evaluation runtime is maintained separately in the private Agent Plugins
project. From that project's checkout, plan a paired baseline and candidate
trial against this public corpus (replace the three explicit paths):

```sh
public_repo=/absolute/path/to/agent-plugins
trial_artifacts=/absolute/path/to/local-trial-artifacts

uv run --locked python -m agent_plugins.agents.evals.evaluate_skill_outputs \
  --repo-root "$public_repo" \
  --skill product-development:diagnose-problem \
  --eval-root "$public_repo/evals/owned-workflows/diagnose-problem" \
  --tier smoke --baseline-without-skill --no-run \
  --artifact-root "$trial_artifacts/output"

uv run --locked python -c 'from agent_plugins.agents.evals.evaluate_skill_triggers import main; raise SystemExit(main())' \
  --repo-root "$public_repo" \
  --skill product-development:diagnose-problem \
  --eval-root "$public_repo/evals/owned-workflows/diagnose-problem" \
  --mode real --runs 1 --no-run \
  --artifact-root "$trial_artifacts/trigger" \
  --json "$trial_artifacts/trigger/report.json"
```

Select another suite by changing both `--skill` and `--eval-root`. `--no-run`
prepares the local plan without model or provider calls. Authorized execution
requires an explicit `--model MODEL` and removal of `--no-run`. A trigger proxy
is a separate deterministic check (`--mode proxy`), not native discovery proof.
The public repository does not depend on or ship that private runtime.

Assess package/session provenance, exact skill-body exposure, procedure
adherence, independently checked artifacts, and baseline comparison separately.
An absent or unsupported skill-body observation is unknown, not proof of a
negative trigger. This small corpus is a smoke qualification rather than a
representative usefulness benchmark; add cases only for observed gaps or a
specific adoption decision.
