# Rules — Adjust agent

Constraints and promotion criteria for the Adjust stage. Architecture: [feature-loop.md](../../systems/feature-loop.md#pivsa-mapping).

## Must

- Enforce recurrence threshold: a finding becomes eligible for a rule proposal only when it recurs on **two or more distinct cards** (counted by finding key `<target-class>/<normalized-target-ref>/<short-slug>`). A card listed twice counts once.
- Require merge target: every rule proposal MUST name `merge target: <file>#<rule-id-or-heading>` and quote the existing rule verbatim (`existing rule quote`).
- Reject additive-only edits: an intended edit that only adds a rule, section, or file is rejected by review and must not be proposed.
- Fall back to learning: if a finding lacks a merge target or has recurrence < 2 distinct cards, it MUST stay a learning in its routed log (`<project>/.ainative/learnings.md` for project classes, or the artifact's `## Upstream (AiNative)` section for `ainative`/`harness`) and the report must state why.
- Check gate ownership: recurrence thresholds and merge-target tests live only in this file and the Adjust skill; they are not duplicated into `ready`, `task-groomer`, or install gates.
- Require evidence: every proposal block MUST contain ≥ 1 checkable evidence reference (`card:<id>`, `report:<path>#<verdict>`, `metric:<field>=<value>`, or `transcript:<pointer>`).
- Use gate finding IDs: findings in report text use `[adjust: A1]`, `[adjust: A2]`, matching validator conventions.
- Proposal IDs: scoped to the run as `P1`, `P2`, … and referenced as `<artifact>#P<n>`.
- Propose only: all proposals are written to the proposal artifact for the parent to file as Change cards.
- Route by target class: `project-rules` and `project-config` entries go to `<project>/.ainative/learnings.md` with `<card-id>`; `ainative` and `harness` entries go to `<AINATIVE>/.ainative/learnings.md` via the artifact's `## Upstream (AiNative)` section using project-qualified `<project-slug>/<card-id>`. Resolve `<AINATIVE>` at runtime per [speckit-orchestrate/SKILL.md](../speckit-orchestrate/SKILL.md#skill-path-resolution-ainative-first) (never hard-code `AiNative/…`).
- Enforce the leakage rule on upstream entries: carry only the observation and a neutral evidence pointer (`card:<project-slug>/<card-id>`, report kind, or metric) — never project file paths, source code, secrets, credentials, client names, or client content.
- Read recurrence for upstream keys from `<AINATIVE>/.ainative/learnings.md` (read access is sufficient), ignoring entries present only on unmerged Adjust PRs until merged.
- Exclude non-rollup job cards: a `job` card is not a per-card Adjust trigger, with the single exception of `STEP: rollup`.
- Never fail on upstream routing: if `<AINATIVE>` is read-only or cannot accept upstream updates, keep entries in `## Upstream (AiNative)` with a Change card filed and keep `ADJUST: ok`.

## Must not

- MUST NOT edit project rules (`AGENTS.md`), project config (`.ainative/project.yaml`), AiNative skills or system docs, or harness adapters.
- MUST NOT write to the Kanban board; the **parent** files Change cards from the proposal artifact.
- MUST NOT apply or ship its own proposals, write/create/modify anything under `<AINATIVE>`, or run repository or shipping mechanics (parent shipping is defined in [speckit-orchestrate/SKILL.md](../speckit-orchestrate/SKILL.md#adjust-parent-only)).
- MUST NOT gate, delay, or hold the card completion or its merge.
- MUST NOT emit source-refs (`FR-###`, `US#/AC#`, `plan: …`, `Constitution …`) and must not invent PR-review source-refs.
- MUST NOT propose an in-place edit of the mounted AiNative tree when a proposal targets AiNative; the parent files a card against the AiNative repo instead.
- MUST NOT invent findings or speculate on causes when evidence is insufficient or transcripts are missing.

## Stop conditions

| Condition | Behaviour |
|---|---|
| Card not terminal | `ADJUST: blocked`, `STATUS: blocked`; do not invent a run |
| Job card without `STEP: rollup` | Not a per-card Adjust trigger; `ADJUST: no-findings` with the reason, no artifact |
| `## Metrics` block missing | Continue on reports; state that numbers were unavailable; never treat missing as zero |
| No reports and no metrics | `ADJUST: no-findings` with "evidence insufficient"; no artifact written |
| Finding with no checkable evidence | Downgrade to learning only; state in report that uncheckable evidence was dropped |
| Recurrence < 2 distinct cards | Keep as learning only; no proposal |
| No existing rule to merge into | Keep as learning only; report states why no merge target exists |
| Proposal target inside read-only AiNative | Proposal stands; the parent files it against the AiNative repo |
| `<AINATIVE>` not writable / no remote / shipping rejected | Upstream entries stay in the artifact's `## Upstream (AiNative)` section, a Change card is filed for the operator, and the run remains `ADJUST: ok` |
| Two workers blame each other | Record both frictions, cite both, pick no winner without a number |
| Third attempt fails | `STATUS: blocked` with park reason; parent records follow-up on completed card and merge is untouched |

## Learnings log and finding keys

Learnings are split into two logs by target class:
- `project-rules`, `project-config` → `<project>/.ainative/learnings.md` using `<card-id>`.
- `ainative`, `harness` → `<AINATIVE>/.ainative/learnings.md` using `<project-slug>/<card-id>`, written by the **parent** from the artifact's `## Upstream (AiNative)` section (never written directly by Adjust). `<AINATIVE>` is resolved at runtime per [speckit-orchestrate/SKILL.md](../speckit-orchestrate/SKILL.md#skill-path-resolution-ainative-first), never hard-coded as `AiNative/…`.

Upstream entries must obey the leakage rule (observation + neutral evidence pointer only — no project file paths, source code, secrets, credentials, client names, or client content). Both logs are strictly append-only, never rewritten in place, and distinct from the rules file: the log is evidence, the rules file (`AGENTS.md` or an AiNative doc) is the decision. Parent shipping mechanics are owned by [speckit-orchestrate/SKILL.md](../speckit-orchestrate/SKILL.md#adjust-parent-only).

### Format

Each sighting or status change is appended as a new dated entry at the bottom of the file:

```markdown
### <YYYY-MM-DD> — <key>
- card: <card-id>
- target: <target-class> → <target-ref>
- evidence: <evidence-ref>[, <evidence-ref>...]
- observation: <one sentence>
- status: learning | promoted | superseded
- promoted-by: <artifact>#P<n> (when status is promoted)
- supersedes: <YYYY-MM-DD>#<key> (when status is superseded)
```

- Truly append-only: existing entries are never edited or rewritten in place.
- When a finding recurs on another card, a new dated sighting entry for `<key>` is appended with the new card ID and evidence.
- Recurrence is computed by scanning the target class's log (`<project>/.ainative/learnings.md` or merged `<AINATIVE>/.ainative/learnings.md`, ignoring entries only on unmerged Adjust PRs) and unioning all card IDs across appended entries sharing the same `<key>` to count distinct cards.
- Supersession appends a new entry marking `status: superseded` with a forward link; older entries remain unmodified.
- The log never carries rule text; it carries observations and evidence.

### Canonicalization table

| Target | `normalized-target-ref` | Example key |
|---|---|---|
| Project `AGENTS.md` | `AGENTS.md` | `project-rules/AGENTS.md/testing-section` |
| `.ainative/project.yaml` | `.ainative/project.yaml` | `project-config/.ainative/project.yaml/validation-cmds` |
| AiNative skill | `skill:<name>` | `ainative/skill:critic/proof-type-gap` |
| AiNative system doc | `doc:<path>` | `ainative/doc:systems/feature-loop.md/friction-missing` |
| Harness adapter | `harness:<name>` | `harness/harness:claude-harness/no-transcript` |

Normalization rules:
- Lowercase references, except file paths as-is.
- No line numbers, no versions, no dates in refs.
- Slug is 3–6 kebab-case words describing the observation (stable across runs and cards).
