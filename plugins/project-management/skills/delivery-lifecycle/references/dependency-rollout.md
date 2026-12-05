# Dependency rollout

Use this procedure for shared presets and other dependency updates across one or
more consumers. A release receipt, matching lockfile, or green subset of tasks
cannot establish that a changed policy has been enabled across the consumer.

1. Start from each consumer's current committed integration revision. Inventory
   workspaces, importers, local shadows, runtime and peer constraints, existing
   suppressions and configuration overrides, and normal CI entry points. Confirm
   exact package versions and artifact integrity with the registry or producer
   receipt. Use the existing package manager and upgrade workflow.
2. Before opening a consumer PR, install the proposed artifact in an isolated
   checkout and compare effective settings and diagnostics across the complete
   affected surface. Include application, library, tooling and test paths when
   the updated policy reaches them. Run baseline and candidate with the same
   tracked file inventory. Record counts by rule and scope, and investigate
   missing coverage, new findings and unexplained rule changes. For other
   dependencies, use the affected consumer contracts and compatibility checks.
3. Fix genuine findings and regressions locally. Preserve independent gates.
   Document and verify any narrowly justified exception allowed by the consumer.
   Keep pin/configuration and remediation commits reviewable within one candidate.
   Deliver a partial stage only when the user has agreed to a staged rollout
   after seeing the full inventory and remaining work.
4. Require the refreshed complete candidate to pass the consumer's normal
   verification before its first push. Reuse validated local artifacts safely
   where supported. Open one review per consumer for the complete scope when
   practical. Use hosted CI, release and cleanup policy to verify that exact
   candidate before recording adoption.
5. Rerun the cross-consumer report after delivery. Account for the complete
   declared scope, artifact identities, remaining work, and delivery receipts
   before closing a rollout or claiming a no-op.
