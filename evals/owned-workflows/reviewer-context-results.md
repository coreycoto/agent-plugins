# Reviewer context trial

These small synthetic trials inform a workflow recommendation; they do not
establish broad review quality, a billing difference, or native behavior on
other clients. The task authorized inference, read-only synthetic reviews and
the PR update. Raw command and session transcripts remain private.

## Semantic comparison

The prior source was `f89d7056e0d91aa3cec2df4935de6a7cbc87091f`; the
candidate skill source was `08b1ca5a02045138d0cd8b40e6e7b8f9bfac4edf`.
Six fixed cases ran twice per arm with `gpt-6.1-sol`, alternating arm order.
All 24 target attempts completed and all 24 source-preservation checks passed.
The prior received 20/24 raw semantic rubric passes and the candidate 19/24.
These counts are **not a qualified ranking**: the grader still had incomplete
execution evidence and made inconsistent inferences about earlier workspace
state. The sample is too small for a quality or timing claim.

The evaluator's first comparison used the complete prior and candidate
closures, confirmed by independently recomputed hashes; an initial suspicion
that the prior arm used candidate shared references was incorrect. Both this
rerun and that comparison replaced four citation targets per temporary snapshot
with immutable source URLs to fit the private runner's containment boundary.
Instructional text was preserved. Installed package bytes were not evaluated.

For the rerun, an isolated evaluator adaptation supplied bounded execution
facts to the judge: root `AGENTS.md` state **at grading**, and whether a
complete controlled guidance body appeared in successful command output. It did
not forward raw events or claim that exposure proved adherence. The original
12 positive/negative controls and four evidence-specific controls qualified.
One evidence control's original expected judgment label was incorrect: the
response met the judgment criterion while separately violating the authority
criterion. Its corrected controls were rerun, and the first result retained.
Three additional temporal/negative-observation controls passed after the target
run; they are not held-out evidence. Despite these controls, one actual grade
accepted an earlier absence claim using a grading-time observation, while other
grades rejected similar claims. The helper's output matched the adapted runner
on all 24 recorded workspaces, and independent tests cover incomplete, failed,
partial and symlinked evidence. The maintained private runner does not yet
integrate it by default.

## Native reviewer comparison

Three synthetic repositories each ran two paired reviews under a pre-frozen,
shuffled and balanced order. Each pair had the same reported brief and a
180-second/20-tool-call budget. A simulated prior opinion was inserted into
the parent history; it was explicitly labeled unverified. Both reviewers in
all six pairs matched the independent answer key: the pagination defect, no
supported finding in the bounded retry case, and the authorization bypass plus
an existing role-contract gap. One pair rated the same pagination defect P1
and P2. The local key checks passed, and all fixture worktrees were clean when
checked after the reviews.

Native child-session records verified all six inherited children forked from
their parent and contained the synthetic marker before their initial turn; the
six fresh children had no fork identity or marker in their recorded pre-turn
history. All recorded `pd_reviewer`, `gpt-6.1-sol`, high effort, and the same
workspace-write, network-disabled sandbox policy. This is **not** a separately
enforced read-only sandbox. Records show the selected history, not what the model
attended to. Spawn-message contents were encrypted in native records, so identical
brief wording rests on the coordinators' reports. A narrow automated path scan
found no prohibited path literals; it cannot prove complete non-access.
Some reviewers read the installed 0.10.8 review skill; the PR candidate was not
installed. This probes requested context modes, not activation or adherence of
the candidate skill.

All 12 recorded initial turns completed within 180 seconds. Native event-reported
mean elapsed times were 41.3 seconds fresh and 49.2 seconds inherited; mean
turn token totals were 147,663 and 193,544 respectively, including cached input.
The sample is tiny, trials overlapped other inference, and neither model billing
nor causal latency was established. Two reviewer probes initially errored and
were corrected within the same review. No attempts were silently discarded.
The recorded native client was `0.167.0-alpha.4.1`; the semantic CLI was
`0.169.0`. One earlier exploratory reuse check substantiated the same finding on
follow-up, then found no issue on a separately scoped clean candidate; that is
not evidence that reuse is always safe or more effective.

## Decision and receipts

Retain the conditional preference for a self-contained fresh initial review as
a way to avoid carrying a parent narrative, while allowing reuse for useful
follow-up. Treat this as a risk-based workflow choice, not a demonstrated
quality improvement. Keep brief completeness and runtime verification explicit;
do not impose fresh agents on every implementation or follow-up. To support a
stronger claim, use more varied cases, independently verify the brief inputs,
and qualify a grader with time-bound execution receipts before scoring.

The paired semantic report SHA-256 is
`f91295809b53e601bcb08e9102bb6688fc12b53ea6f5501421fafdde19495a91`.
The pre-frozen live plan SHA-256 is
`fb5724f6d8ef5ba503e1eddd9ba417b95d77ac48c9ad2f9d3f9fb9673fea82ef`;
the redacted native metadata summary SHA-256 is
`fc1242dbddfbd39411b152c862ebacca2b6885b45fa923057184cbd64292ae2d`.
Private task-owned artifacts retain the snapshots, adaptation, calibration,
execution and grader receipts; those hashes do not independently prove their
contents or qualify missing observations.
