# Contract: Adjust skill folder and compact report

**Feature**: `specs/004-adjust-stage` | **Requirements**: FR-001, FR-002, FR-007, FR-008, FR-009–FR-018, FR-043, FR-045–FR-053 | **Plan**: [../plan.md](../plan.md) (W1, W11)

---

## Folder

`AiNative/docs/agents/adjust/` — shape copied from `docs/agents/template/`, sibling of `critic/`, `tester/`, `change/`.

| File | Must contain | Must not contain |
|---|---|---|
| `SKILL.md` | Frontmatter `name: adjust` (matches folder), `description` = WHAT + WHEN in third person, `disable-model-invocation: true`; body: inputs in priority order, the 8-step procedure, output contract, `no-findings` path, compact report | Board mechanics, harness paths, hook names, database tables, any rule-editing instruction |
| `AGENTS.md` | Purpose paragraph, `## When to use` (trigger: a card reached a terminal state, or a weekly roll-up card), `## Inputs`, `## Outputs`, `## Supporting files` table | Duplicated procedure |
| `rule.md` | Must/must-not list, recurrence threshold, merge-target requirement, stop conditions, park behaviour, ID rules, target-class routing (which log each class writes to) | A second copy of the metrics or `FRICTION` grammar (link instead), and **no** branch/worktree/commit/push/PR instruction — those live in `speckit-orchestrate/SKILL.md` (FR-048) |

Registered in `AiNative/docs/agents/README.md` agents table:

| Agent | Hermes use | Purpose |
|---|---|---|
| `adjust` | Feature-loop Adjust (after UAT + merge, and on non-merging terminal states) | Turns a finished card's numbers, reports, and `FRICTION` lines into learnings entries and evidence-backed proposals; proposes only |

---

## Inputs (priority order — must be stated in this order in `SKILL.md`)

1. **Hard numbers from the card** — path, terminal state, `## Metrics` block (loop-back counts per stage, UAT outcome and reasons, tokens, cost, wall time), dispatch/state history.
2. **Compact reports and their `FRICTION` lines** — the reports listed on the card, their verdict fields, and the friction lines, with a count of how many reports carried one.
3. **Raw transcripts, through the harness adapter, only to investigate an anomaly** already visible in (1) or (2). Never the first thing read, never required.

Statement that must appear: *"Adjust runs from (1) and (2) alone. Transcript access is an optional drill-down, never a prerequisite."* A card with neither reports nor metrics still runs and reports evidence insufficiency.

---

## Procedure (8 steps, in `SKILL.md`)

1. **Confirm the trigger** — the card is in a terminal state (merged, blocked, parked, killed, abandoned) or is a `STEP: rollup` card. A **job card is not a per-card trigger**; only a `STEP: rollup` job card is, and scheduling it belongs to the operator or a harness adapter (FR-053). If the card is still active, stop with `STATUS: blocked` and say the card is not terminal.
2. **Read the numbers** — the `## Metrics` block and the state/dispatch history. Note which fields are `unknown`/`n/a` and why that matters.
3. **Read the reports** — every report artifact named on the card; extract verdicts, findings, and `FRICTION` lines; count reports seen vs reports carrying a friction line.
4. **Build candidate observations** — one line each, keyed `<target-class>/<normalized-target-ref>/<slug>` (D8). Group by key. Drop anything with no evidence reference.
5. **Check recurrence** — read the log the key's class routes to (FR-045): `.ainative/learnings.md` for `project-rules`/`project-config`, `<AINATIVE>/.ainative/learnings.md` for `ainative`/`harness` (create the project log on first writing; read access is enough for the upstream log). Union the `cards` of entries sharing each key, add the current card if not present (upstream: `<project-slug>/<card-id>`), and count **distinct cards**. Entries present only on an unmerged Adjust PR are ignored (FR-051).
6. **Decide per finding** — 1 distinct card ⇒ learning only. ≥ 2 distinct cards ⇒ eligible for a proposal **only if** an existing rule can be named as the merge target. No merge target ⇒ stays a learning, with the reason.
7. **Write** — append project-class learnings to `.ainative/learnings.md`; put `ainative`/`harness` entries in the artifact's `## Upstream (AiNative)` section (project-qualified card id, neutral evidence pointer, no project path/code/secret — FR-046, FR-047). Then write the proposal artifact with the header and one block per proposal. Nothing else is written, and nothing under `<AINATIVE>` is written (FR-048).
8. **Report** — emit the compact report below. `ADJUST: no-findings` when nothing survived, with the evidence actually checked. `STATUS: blocked` on an unresolvable input problem; after three attempts the parent parks and completes the card.

**Hard prohibitions (must be verbatim in `rule.md`)**: Adjust MUST NOT edit
project rules, project config, AiNative skills or system docs, or harness
adapters; MUST NOT write to the board; MUST NOT write, create, or modify
anything under `<AINATIVE>`; MUST NOT run git or PR mechanics (no branch,
worktree, commit, push, or PR — the parent owns those, FR-048); MUST NOT apply,
stage, commit, or ship its own proposals; MUST NOT gate, delay, or hold the card
or its merge.

---

## `## Upstream (AiNative)` routing (FR-045–FR-052)

The skill must state the routing split and the artifact anchor; the section shape
itself is owned by [proposal-artifact.md](./proposal-artifact.md) § 1.1 and is
linked, not restated.

| Target class | Log | Card id in the log |
|---|---|---|
| `project-rules`, `project-config` | `<project>/.ainative/learnings.md` | `<card-id>` |
| `ainative`, `harness` | `<AINATIVE>/.ainative/learnings.md` (upstream) | `<project-slug>/<card-id>` |

- `<AINATIVE>` is the AiNative repo root per `speckit-orchestrate/SKILL.md` § Skill
  path resolution — resolved at run time, never the literal `AiNative/…` string.
- Adjust writes upstream entries into the artifact's `## Upstream (AiNative)`
  section ([proposal-artifact.md](./proposal-artifact.md) § 1.1) and reports the
  count on the `UPSTREAM:` line. It does not resolve repositories, cut branches,
  or open PRs.
- **Leakage rule**: upstream entries carry the observation and a neutral evidence
  pointer (`card:<project-slug>/<card-id>`, a report kind, a metric) only. No
  project file path, source code, secret, credential, client name, or client
  content.
- **Upstream routing never blocks** (FR-050): read-only mount, no remote, not a
  git repo, permission error, or push rejection ⇒ the section stays in the
  artifact, a Change card is filed, and the run is still `ADJUST: ok`.
- **The parent ships** — the three route cases (umbrella one-branch, separate
  writable checkout, artifact-only) are contracted in
  [proposal-artifact.md](./proposal-artifact.md) § 1.1 and stated in
  `speckit-orchestrate/SKILL.md`; the skill links to them. Under `keep-local` the
  parent pushes nothing and opens no PR while the run still wrote its outputs
  (FR-059).

---

## Output contract

Two writes, both in the card worktree:

| Path | Shape |
|---|---|
| `.ainative/learnings.md` | Append-only entries per [data-model.md § 3](../data-model.md#3-learningsentry) — project classes only |
| `.ainative/adjust/<YYYY-MM-DD>-<card-id>.md` (or `<YYYY>-W<ww>-rollup.md`) | Header + one block per proposal per [proposal-artifact.md](./proposal-artifact.md), plus the `## Upstream (AiNative)` section when `ainative`/`harness` findings survived |

The **parent** files the Change cards from the artifact and copies both files
onto the base branch (D5). Persistence failure is a follow-up item, never a hold.

---

## Compact report

```text
FLOW_ID: <flow id>
ADJUST: ok | no-findings | blocked
EVIDENCE_USED: card, reports | card, reports, bundle:<ref> | card
LEARNINGS: <count appended, or 0>
UPSTREAM: none | <count in the artifact's ## Upstream (AiNative) section>
PROPOSALS: <none, or one line each: P<n> | target-class | target ref | merge-target-or-none | evidence-ref>
ARTIFACT: <path, or none>
SUMMARY: <one paragraph: what was checked, what survived, what was dropped and why>
FRICTION: <target-class> | <observation> | <evidence-ref>
STATUS: ok | stuck | blocked
```

`FRICTION` has exactly **two** permitted forms (per
[friction-line.md](./friction-line.md), the single statement): the three-field
form above, or the whole line `FRICTION: none`. There is no fourth `| none`
segment — a clean run is the two-token line, not a form with an empty tail.

Field rules:

| Field | Rule |
|---|---|
| `ADJUST` | `ok` = proposals filed; `no-findings` = nothing survived, evidence listed in `SUMMARY`; `blocked` = could not read a required input |
| `EVIDENCE_USED` | Exactly the classes used; `bundle:` only with a pointer |
| `LEARNINGS` | Entries appended this run (0 is valid with `ok`, e.g. a proposal promoted from an older entry); project log only |
| `UPSTREAM` | `none` when no `ainative`/`harness` entry survived; otherwise the count in the artifact section. This is the parent's signal to run the FR-049 route; it never carries the branch, commit, or PR decision |
| `PROPOSALS` | One line per proposal; `merge-target-or-none` is `none` only for the learning-only case, which must not be listed here — a proposal line with `none` is a defect |
| `ARTIFACT` | `none` only with `ADJUST: no-findings` |
| `SUMMARY` | Must state the report count and the friction-line count (e.g. "9 reports, 7 with FRICTION") — this is how missing lines stay visible |
| `FRICTION` | This run's own friction: either the three-field form or exactly `FRICTION: none`. Usually `none` |
| `STATUS` | Worker status; a park is `blocked`, never `ok` with a note |

---

## Stop conditions (`rule.md`)

| Condition | Behaviour |
|---|---|
| Card not terminal | `ADJUST: blocked`, `STATUS: blocked`; do not invent a run |
| Job card without `STEP: rollup` | Not a trigger; `ADJUST: no-findings` with the reason, no artifact (FR-053) |
| `## Metrics` block missing | Continue on reports; say the numbers were unavailable; never treat as zero |
| No reports and no metrics | `ADJUST: no-findings`, "evidence insufficient", no artifact |
| Finding with no checkable evidence | Learning only; the report says the evidence was dropped |
| Recurrence < 2 distinct cards | Learning only; no proposal |
| No existing rule to merge into | Learning only; the report names why no merge target exists |
| Proposal target inside read-only AiNative | Proposal stands; the parent files it against the AiNative repo |
| `<AINATIVE>` not writable / no remote / push rejected | Upstream entries stay in the artifact section, a Change card is filed, and the run is still `ADJUST: ok` (FR-050) |
| Two workers blame each other | Record both frictions, cite both, pick no winner without a number |
| Third attempt fails | `STATUS: blocked` with the park reason; the parent records the follow-up and completes the card |

---

## Identifier rules (FR-043)

- Finding ids use the existing gate style: `[adjust: A1]`, `[adjust: A2]` — in the report's `PROPOSALS`/`FINDINGS` text only.
- Adjust must **not** emit source-refs (`FR-###`, `US#/AC#`, `plan: …`, `Constitution …`) and must not invent PR-review source-refs.
- Proposal ids are `P1`, `P2`, … scoped to one run/artifact; a proposal is referenced as `<artifact>#P<n>`.

---

## Acceptance (checked by TF-2, TF-5, TF-6, TF-9, TF-13)

Skill folder exists with the three files and the frontmatter name; the inputs
appear in the stated order; the prohibitions are verbatim in `rule.md`; the
report has all ten fields; `ADJUST: no-findings` is documented with an evidence
list; recurrence and merge-target appear in `rule.md` and nowhere else; the
routing table, the leakage rule, and the `UPSTREAM:` line appear here and carry
no git or PR mechanic.
