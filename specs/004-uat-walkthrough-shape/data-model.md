# Data model: Fixed-shape UAT walkthrough and slim PR Evidence

Logical entities for documentation and PR-body contracts. No runtime database, no new manifest fields, no scripts. `FEATURE_DIR` is `specs/004-uat-walkthrough-shape` from `.specify/feature.json`.

## UAT block (feature and change PRs only)

The fixed shape of `## Walkthrough` written by the parent on first ship and refreshed on same-PR ship. Single canonical copy lives in `AiNative/docs/agents/speckit-orchestrate/SKILL.md` under `### UAT block (feature and change paths only)`; other docs link to it.

| Field / section | Rules |
|---|---|
| Placement | `## Walkthrough` is the **first** section of the PR body; `## Evidence` is the **last**. Heading names unchanged. Host-template sections follow in between. |
| Host `## Test plan → Manual` | Filled with `See ## Walkthrough.`; steps are not written twice. |
| `### UAT — round <ROUND>` | UAT round number from the parent; first UAT is `ROUND: 1`, each fail increments it (unchanged). |
| `**Changed since round <n-1>:**` | Same-PR refresh and only when `ROUND > 1`: first line inside the round heading, directly under it and before “What changed for you”, 1–2 lines. Absent when `ROUND` is 1 (first ship, and any refresh within round 1). |
| `**What changed for you:**` | One plain sentence. |
| `**Must check (<k>):**` | At most 3 (`k ≤ 3`) human-judgment checks. Each: plain-word outcome, deep link, `You should see:`, `Fail if:`. |
| `**Also needs your judgment (<m>):**` | Shown only when more than three human-judgment items exist (`m > 0`); holds every extra human-judgment item in the same shape, numbered continuing from the must-checks (`k+1` … `k+m`) so `<check#>` can name any item in either list. Never omitted and never labeled “Optional”. |
| `**Optional dig:**` | Links only to items already proven by an Evidence row; may be empty. |
| `**How to answer:**` | Reply to the UAT park message (not on the PR): `UAT PASS` / `UAT FAIL <check#>[,<check#>] — <what you saw>`; `<check#>` covers both lists (must-checks and extras). |
| Machine-checks line | The template's last line (`Machine checks are already proven in [Evidence](#evidence)…`) appears only when `EVIDENCE: included`; when `EVIDENCE: none` one plain line — `No evidence manifest is attached to this PR.` — replaces it. |
| Deep link | `/blob/<head-sha>/<path>?plain=1#L<n>` pointing at current PR head SHA; regenerated on every ship. |
| Plain language | No internal IDs (`FR-*`, `SC-*`, `TF-*`, `US*`, `U*`), no shell commands, no “open file X and check A, B, C” lists, no task-list checkboxes. |
| UI/app additions | Preview URL, seeded test account, expected screen in plain words; screenshot handling follows `validation-layer.md`. |
| Job PRs (including learn) | Keep today's `## Walkthrough` (learn: “read the finding; the decision is already in it”); no UAT block and no reply grammar. |

**Validation rules**:
- Every check comes only from spec acceptance scenarios (`Then` → “You should see”; negation → “Fail if”), plan test flows, `quickstart.md`, implement summary (on change PRs: the change report and the task description), or tester manifest. No invented checks, expectations, or time estimates.
- Mechanical facts (grep results, exit codes, link validity) are Evidence rows, never must-checks.
- More than 3 human-judgment items: extras go under “Also needs your judgment”, ship `SUMMARY` signals the excess, no re-split at ship time.

**State transitions** (unchanged semantics; only presentation documented):
- First ship (`ROUND: 1`) → render block without `Changed since round` line or `Earlier rounds` history.
- Same-PR refresh at new head → rewrite block/links at the new head with the **current** `ROUND` (it increments only on a UAT fail; a refresh after pr-review stays in the same round), regenerating every link; when `ROUND > 1`, add `Changed since round <n-1>` and collapse earlier findings + resolutions into one `<details><summary>Earlier rounds</summary>…</details>` at the end of `## Walkthrough`; same PR URL, never a second PR.

## UAT park message and reply channel

Parent's existing park message to the operator is the only accepted answer channel.

| Field | Rules |
|---|---|
| Channel | Reply to the parent's UAT park message only. PR comments are not read as UAT answers. |
| Content | PR URL, `ROUND`, “What changed for you”, the must-check titles and the titles of any **Also needs your judgment** extras, and the reply grammar. |
| Grammar | `UAT PASS` / `UAT FAIL <check#>[,<check#>] — <note>`. |
| `UAT PASS` | Runs the existing **Merge** procedure unchanged (mergeability, required checks, head = validated head, merge commit pinned to validated head). |
| `UAT FAIL …` | Runs the existing loop-back with findings and `ROUND + 1`; same worktree/branch/PR. |
| Any other reply | Parent asks once for a pass/fail answer; never guesses. |

## Evidence block (`## Evidence`)

Mandatory last section of the PR body. Sourced from the tester manifest `specs/<flow>/evidence.md` (restamped to pushed head SHA without a SHA-only follow-up commit). Single canonical shape in `speckit-orchestrate/SKILL.md` under `### Evidence shape`.

| Field / section | Rules |
|---|---|
| Heading | `## Evidence`, mandatory, unchanged name, always last; never replaces `## Walkthrough`. |
| Summary line | `<N> flows at <short-sha> · tester <PASS|FAIL> · failed rows: <none | criterion names>` |
| Summary inputs | Only manifest row count, short SHA, tester verdict, and rows with non-zero exit code listed by criterion text. Claims no per-row PASS/FAIL beyond that. |
| Inline screenshots | Only where `validation-layer.md` allows it (private repos only, after secrets check); placed directly under the summary line and above the collapsed table. |
| Manifest table | Content and six columns unchanged: `Acceptance criterion | Flow name | Command | Exit code | Artifact path(s) | Commit SHA`. Sits inside `<details><summary>Full evidence table (<N> rows)</summary>` (decision R-1 verifies pr-reviewer can still cite the row). |
| Bulky captures | Pointer below `</details>`: CI artifact name or URL (traces, videos, large images). |
| Missing/empty/invalid manifest | Behavior unchanged: still include `## Walkthrough` and `## Evidence`; report `EVIDENCE: none`; no fabricated summary — `## Evidence` carries one plain line saying no evidence manifest is attached (no summary line, no table). |

## Round history

| Field | Rules |
|---|---|
| `Changed since round <n-1>` | One 1–2 line summary as first line inside the round heading on same-PR refresh when `ROUND > 1`; absent when `ROUND` is 1. |
| Collapsed history | One `<details><summary>Earlier rounds</summary>…</details>` at the end of `## Walkthrough` containing each earlier round's findings plus resolution; nothing else duplicated. |
| Identity | Same PR URL, same worktree/branch; no second PR. |

## Screenshot rule (single full statement)

Canonical full statement lives once in `AiNative/docs/systems/validation-layer.md` § Evidence hygiene. Other docs point to it or use the short phrase “inline small screenshots only where validation-layer allows it”.

| Dimension | Rule |
|---|---|
| Visibility source | Parent determines repo visibility from the repo (`gh repo view --json visibility`). |
| Private repo | Small PNG/JPEG screenshots **≤ 500 KB per image** may be inlined in `## Evidence` directly under the summary line **only after the parent checks them for secrets**. |
| Public repo | **Never** inline screenshots; use CI artifact links only. |
| Other captures | Traces, videos, larger images use CI artifact links (local/CI-only, never committed). |
| Pointing docs | `speckit-orchestrate/SKILL.md`, `_skills/test-execution/SKILL.md:71`, and `specs/001-pivs-evidence-bundle/spec.md` FR-007 must agree with / point to this rule. |

## Canonical document ownership

| Document | Role | Must not contain |
|---|---|---|
| `AiNative/docs/agents/speckit-orchestrate/SKILL.md` | Only copy of UAT template, seven numbered rules, placement, refresh rule, reply channel/grammar, Evidence shape | — |
| `AiNative/docs/systems/feature-loop.md` | `ship` and `uat` rows link to SKILL.md UAT block | Copy of template or rules; “policy is being refined” |
| `AiNative/docs/systems/validation-layer.md` | Only full split screenshot rule in Evidence hygiene | Copy of UAT template or Evidence shape |
| `AiNative/docs/agents/_skills/test-execution/SKILL.md` | Points screenshot hygiene to validation-layer | Contradicting “screenshots stay local/CI-only” clause |
| `specs/001-pivs-evidence-bundle/spec.md` | FR-007 wording agrees with split rule; FR-007/SC-005 preserved | Change to mandatory headings or manifest columns |
| `AiNative/CHANGELOG.md` | Unreleased entry describing the change | Version bump or new release section |

## Relationships

```text
tester manifest (specs/<flow>/evidence.md, gitignored)
  └── parent Ship builds PR body
        ├── ## Walkthrough (first) — UAT block (feature/change only)
        │     ├── round, what changed, ≤3 must-checks, extras if m>0, optional dig, grammar
        │     └── same-PR refresh: changed-since line + collapsed earlier rounds
        ├── host template sections (Test plan → Manual = "See ## Walkthrough.")
        └── ## Evidence (last)
              ├── summary line (<N> flows, short SHA, verdict, failed rows)
              ├── inline screenshots (private repos only, ≤500 KB, secrets-checked)
              ├── <details> unchanged manifest table </details>
              └── bulky captures pointer
                    └── pr-reviewer evidence audit cites manifest / PR table row (R-1)
```
