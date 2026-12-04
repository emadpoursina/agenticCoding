# Contract: proposal artifact and learnings log

**Feature**: `specs/004-adjust-stage` | **Requirements**: FR-012–FR-017, FR-019–FR-024, FR-045–FR-049 | **Plan**: [../plan.md](../plan.md) (W1, W6, W11) | **Research**: [../research.md](../research.md) (D5, D8, D13)

Adjust's only writes. Both live under `.ainative/` in the managed project's
repository (AiNative's own copies under `AiNative/.ainative/`). Neither file is
pre-created by this feature.

---

## 1. Proposal artifact

Path: `.ainative/adjust/<YYYY-MM-DD>-<card-id>.md` — date = run date UTC, card id
= board id. Weekly roll-up: `.ainative/adjust/<YYYY>-W<ww>-rollup.md`.

```markdown
# Adjust — card <card-id>

- flow: <FLOW_ID>
- path: feature | change
- terminal: merged | blocked | parked | killed | abandoned  (closed_at: <ISO-8601 UTC>)
- evidence: card-data[, reports][, bundle:<ref>]
- reports seen: <n> (with FRICTION: <m>)
- learnings appended: <n>

## Learnings (this run)

### <target-class>/<normalized-target-ref>/<slug>
- observed: <YYYY-MM-DD>
- cards: <card-id>
- target: <target-class> → <target-ref>
- evidence: <evidence-ref>
- observation: <one sentence>
- status: learning
- recurrence: <distinct card count> (threshold 2)

## P1 — <short title>

- finding key: <target-class>/<normalized-target-ref>/<slug>
- target class: project-rules | project-config | ainative | harness
- target file: <path or file-class:<…>>
- merge target: <file>#<rule-id-or-heading>
- existing rule quote: "<verbatim text of the rule being replaced or merged>"
- intended edit: <what changes, in reviewer-usable terms; a rewrite or merge>
- evidence:
  - card:<id>
  - report:<path>#<verdict>
  - metric:loops.tester=2
- cards: <card-id>, <card-id>
- status: pending-change-card
```

### Field rules

| Field | Rule |
|---|---|
| `reports seen` | Always printed, even when zero. This is the FR-011 guard: a card with no reports cannot look friction-free |
| `learnings` section | Present with every entry this run appended; a run with proposals but no new learnings still prints the section with `none this run` |
| `recurrence` | Count of **distinct cards**, computed per D8; a proposal line requires ≥ 2 |
| `merge target` | Mandatory in a proposal block; `<file>#<rule-id-or-heading>` must resolve to text in that file |
| `existing rule quote` | Verbatim, ≤ 2 lines. No quote ⇒ no merge target ⇒ no proposal |
| `intended edit` | Must describe a replacement/merge. "Add a new section", "add a rule", "create a file" is a rejected proposal (FR-021) |
| `evidence` | ≥ 1 item; each item is openable by a reviewer |
| `status` | `pending-change-card` until the parent files the card; the parent does not edit the block, it records the card id on the card side |

### Rejection rules (a reviewer rejects the proposal if any holds)

1. Fewer than two distinct cards in `cards`.
2. No `merge target`, or a `merge target` that does not exist in the target file.
3. `intended edit` is additive-only.
4. Evidence list empty, or all items unopenable.
5. Two target classes named in one proposal (exactly one is allowed).
6. Target is an AiNative path but the proposal asks for an in-place edit of the
   mounted tree instead of a card against the AiNative repo (FR-017).

---

## 1.1 `## Upstream (AiNative)` section (FR-045–FR-049)

Present only when at least one `ainative` or `harness` finding survived this run.
It is the only place Adjust writes upstream material: Adjust never writes
`<AINATIVE>` and never runs git (FR-048). The parent reads the report's
`UPSTREAM:` count, then ships the section by one of the three routes below.

```markdown
## Upstream (AiNative)

### ainative/skill:critic/no-class-column
- card: acme-portal/0412
- target: ainative → skill:critic
- evidence: card:acme-portal/0412, report:critic
- observation: The Critic report contract drifted from its owner after a merge.
- recurrence: 2 (threshold 2) — merged upstream log only
```

| Field | Rule |
|---|---|
| Heading | The literal `## Upstream (AiNative)` — a fixed anchor other docs link to |
| `card` | `<project-slug>/<card-id>`, project-qualified so distinct cards count across projects (FR-046) |
| `target` | `ainative` or `harness` only; a `project-*` finding in this section is a defect |
| `evidence` | Neutral pointer only — `card:<project-slug>/<card-id>`, a report *kind*, a metric. No project path, source code, secret, credential, client name, or client content (FR-047) |
| `observation` | One sentence that makes sense in every project, with any pipe character replaced by `/` |
| `recurrence` | Counted from `<AINATIVE>/.ainative/learnings.md`; entries present only on an unmerged Adjust PR are ignored (FR-051) |

**Parent ship routes** (stated once in `docs/agents/speckit-orchestrate/SKILL.md`,
referenced here — any branch/commit/push/PR instruction in this file is a defect):

| Case | Parent does |
|---|---|
| `<AINATIVE>`'s git toplevel is the project repo (umbrella layout) | one `adjust/<card>` branch + one PR carry both logs |
| `<AINATIVE>` is a writable checkout with a pushable remote | separate worktree + `adjust/<project-slug>-<card>` branch in `<AINATIVE>`, append, commit, push, PR against AiNative's base; never writes that checkout's working tree |
| read-only mount, no remote, or not a git repo | section stays in the artifact, one Change card filed for the operator; still `ADJUST: ok` (FR-050) |

Under `keep-local` the parent pushes nothing and opens no PR, and the report says
the outputs are on the local `adjust/<card>` branch (FR-059).

---

## 2. Learnings log

Path: `.ainative/learnings.md` in the managed project — project classes only.
The upstream log (`ainative`, `harness`) is
`<AINATIVE>/.ainative/learnings.md`, written by the **parent** from the artifact's
`## Upstream (AiNative)` section, with project-qualified card ids (FR-045, FR-046).
Both are append-only; never rewritten.

```markdown
# Learnings

Evidence collected by Adjust. A finding becomes a rule only after it recurs on
two or more distinct cards and names an existing rule it replaces or merges into.
The rules file is the decision; this file is the evidence.

## <target-class>/<normalized-target-ref>/<slug>

- observed: 2026-11-26
- cards: 0412, 0431
- target: ainative → skill:critic
- evidence: report:specs/002-agentic-validation/critic.md#FAIL, card:0412
- observation: Critic plan review repeatedly flagged criteria with no proof type.
- status: promoted
- promoted-by: .ainative/adjust/2026-11-26-0431.md#P1
```

| Rule | Detail |
|---|---|
| One `## ` block per key | A second sighting appends its card to `cards` and bumps `observed`; it does not add a block |
| `status` values | `learning` \| `promoted` \| `superseded` |
| `promoted-by` | Artifact path + proposal id; required when `promoted` |
| Supersession | A later key that replaces an earlier one sets the earlier block to `superseded` and links forward; the old lines stay |
| No rules here | A rule text never lives in this file; the log is evidence (FR-024) |
| Distinction from rules file | The log carries observations + evidence; the rules file (`AGENTS.md` or an AiNative doc) carries the decision |

---

## 3. Canonicalization table (finding keys)

| Target | `normalized-target-ref` | Example key |
|---|---|---|
| Project `AGENTS.md` | `AGENTS.md` | `project-rules/AGENTS.md/testing-section` |
| `.ainative/project.yaml` | `.ainative/project.yaml` | `project-config/.ainative/project.yaml/validation-cmds` |
| AiNative skill | `skill:<name>` | `ainative/skill:critic/proof-type-gap` |
| AiNative system doc | `doc:<path>` | `ainative/doc:systems/feature-loop.md/friction-missing` |
| Harness adapter | `harness:<name>` | `harness/harness:claude-harness/no-transcript` |

Normalization: lowercase refs except paths as-is; no line numbers; no versions;
no dates; slug is 3–6 kebab words describing the *observation*, stable across
runs (rewording the observation must not create a second key — keep the slug
descriptive of the finding, not of the card).

---

## 4. Who writes what

| Artifact | Writer | When |
|---|---|---|
| Proposal artifact (incl. `## Upstream (AiNative)` section) | Adjust worker | end of the Adjust step |
| Learnings log (project classes) | Adjust worker | step 7, before the artifact |
| Upstream log `<AINATIVE>/.ainative/learnings.md` | **parent only** | when it ships the artifact section, per the FR-049 route |
| Change card | **parent** | after reading the report; one per proposal line |
| Card `## Metrics` block (or `specs/<flow>/metrics.md` on editor hosts) | **parent** | when the card reaches its terminal state, before Adjust is dispatched |
| Base-branch copy of `.ainative/adjust/*` and `learnings.md` | **parent** | in the existing post-merge base sync; best-effort, never blocking |

If the base-branch copy fails, the artifact stays attached to the card and the
Change card bodies carry target + evidence + intended edit, so no proposal is
lost and no card is held.

---

## Acceptance (checked by TF-5, TF-6, TF-13)

- Artifact path, header fields, and the six rejection rules appear in
  `adjust/SKILL.md` + `rule.md` (or a sibling file in the folder, linked one
  level deep).
- The learnings block shape and the canonicalization table appear once, in the
  skill folder; `feature-loop.md` links to them instead of restating them.
- The proposal shape requires exactly one target class, ≥ 1 evidence item, ≥ 2
  distinct cards, a merge target, and an `existing rule quote`.
- The `## Upstream (AiNative)` section shape, the project-qualified card id, the
  leakage rule, and the three parent ship routes appear here; the routes are
  summarised, with no branch/commit/push/PR instruction in the adjust skill or
  in `docs/systems/**` (FR-048).
