# AiNative learnings log

Append-only. Format and rules: [adjust/rule.md](../docs/agents/adjust/rule.md#learnings-log-and-finding-keys).

### 2026-12-22 — ainative/skill:pr-reviewer/no-ci-evidence-fallback
- card: agenticcoding/004-adjust-stage
- target: ainative → skill:pr-reviewer
- evidence: card:agenticcoding/004-adjust-stage, report:pr-review(round 1)
- observation: The evidence audit asks for a successful CI re-run on the PR head or a documented equivalent, but does not say what counts as the equivalent in a repository with no CI.
- status: learning

### 2026-12-22 — ainative/skill:pr-reviewer/stale-loop-state-wording
- card: agenticcoding/004-adjust-stage
- target: ainative → skill:pr-reviewer
- evidence: card:agenticcoding/004-adjust-stage, report:pi/tasks
- observation: The pr-reviewer agent doc and the agent index still call pr-review an on-demand tool that is not a loop state, while the feature loop doc makes it a required automatic state.
- status: learning

### 2026-12-22 — ainative/skill:speckit-orchestrate/adjust-worktree-removal-trigger-undefined
- card: agenticcoding/004-adjust-stage
- target: ainative → skill:speckit-orchestrate
- evidence: card:agenticcoding/004-adjust-stage, report:critic(round 2, pass 3)
- observation: The Adjust worktree removal step is triggered by a PR or a local commit, so a no-findings run with no metrics stand-in has neither and no defined removal point.
- status: learning

### 2026-12-22 — ainative/skill:speckit-orchestrate/acceptance-checks-not-run-on-baseline
- card: agenticcoding/004-adjust-stage
- target: ainative → skill:speckit-orchestrate
- evidence: card:agenticcoding/004-adjust-stage, report:pi/analyze, report:pi/analyze2, report:pi/amend
- observation: Grep and changed-file acceptance checks written at planning time contradicted existing text or the planned edits, forcing repeated manual re-scoping.
- status: learning

### 2026-12-22 — harness/harness:antigravity-harness/model-id-rejected-between-rounds
- card: agenticcoding/004-adjust-stage
- target: harness → harness:antigravity-harness
- evidence: card:agenticcoding/004-adjust-stage, report:antigravity/converge(failed run 1312df), report:antigravity/converge(retry 69545f)
- observation: A model id accepted in the first round was rejected as unknown in the second, costing one failed dispatch before the parent retried with a current id.
- status: learning

### 2026-12-22 — harness/harness:pi-harness/report-omits-usage
- card: agenticcoding/004-adjust-stage
- target: harness → harness:pi-harness
- evidence: card:agenticcoding/004-adjust-stage, metric:tokens.total=unknown, metric:cost_usd=unknown, transcript:pi-event-logs
- observation: Pi event logs record token and cost usage on each finished message, but the spawn wrapper does not copy it into the run report that the adapter's session bundle names as the usage source, so card metrics show unknown totals.
- status: learning

### 2026-12-22 — harness/harness:antigravity-harness/report-omits-usage
- card: agenticcoding/004-adjust-stage
- target: harness → harness:antigravity-harness
- evidence: card:agenticcoding/004-adjust-stage, metric:tokens.total=unknown, metric:cost_usd=unknown, transcript:antigravity-event-logs
- observation: Antigravity event logs record token usage, without cost, in the final result, but the spawn wrapper does not copy it into the run report, so card metrics show unknown totals.
- status: learning
