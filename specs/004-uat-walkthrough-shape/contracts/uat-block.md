# Contract: fixed-shape UAT block (`## Walkthrough`)

**Canonical location (only copy)**: `AiNative/docs/agents/speckit-orchestrate/SKILL.md`, section `## Ship / UAT (parent only; job skips UAT)`.

**New subsection heading**: `### UAT block (feature and change paths only)` (anchor `#uat-block-feature-and-change-paths-only`).

**Applies to**: feature and change PRs only. Job PRs (including learn) keep today's `## Walkthrough` — the original step-by-step wording sourced from plan test flows, `quickstart.md`, and the implement summary, which the first-ship and same-PR-refresh bullets in `SKILL.md` § Ship action keep for jobs; they get no UAT block and no reply grammar. For learn, keep “The PR `## Walkthrough` is: read the finding; the decision is already in it.”

## Placement (single copy, in the SKILL.md subsection)

`## Walkthrough` is the **first** section of the PR body and `## Evidence` is the **last**. Host-template sections follow in between. When the host template has `## Test plan → Manual`, fill it with `See ## Walkthrough.` and do not repeat the steps. Both `## Walkthrough` and `## Evidence` are mandatory headings with unchanged names; Evidence never replaces the walkthrough.

## Template (verbatim inside the SKILL.md subsection)

```markdown
## Walkthrough

### UAT — round <ROUND>

**What changed for you:** <one plain sentence>

**Must check (<k>):**
1. **<plain-word outcome>** — [<file § section>](https://github.com/<org>/<repo>/blob/<head-sha>/<path>?plain=1#L<n>)
   - You should see: <expected observation>
   - Fail if: <concrete failing observation>

**Also needs your judgment (<m>):**
k+1. **<plain-word outcome>** — [<file § section>](https://github.com/<org>/<repo>/blob/<head-sha>/<path>?plain=1#L<n>)
   - You should see: <expected observation>
   - Fail if: <concrete failing observation>
k+2. …

**Optional dig:** <links to items already proven by an Evidence row; may be empty>

**How to answer:** reply to the UAT park message, never on this PR:
- `UAT PASS`
- `UAT FAIL <check#>[,<check#>] — <what you saw>`

<!-- include the next line only when EVIDENCE: included -->
Machine checks are already proven in [Evidence](#evidence) — no need to re-run them.
<!-- when EVIDENCE: none, write this line instead -->
No evidence manifest is attached to this PR.
```

Include `**Also needs your judgment (<m>):**` only when more than three human-judgment items exist (`m > 0`); never omit those items and never call them “Optional”. Extras are numbered continuing from the must-checks (`k+1` … `k+m`), and `<check#>` in `UAT FAIL <check#>[,<check#>] — <note>` covers both lists. The template's last line is conditional: `Machine checks are already proven in [Evidence](#evidence) — no need to re-run them.` appears only when `EVIDENCE: included`; when `EVIDENCE: none` one plain line — `No evidence manifest is attached to this PR.` — replaces it. Omit `**Changed since round <n-1>:**` and the `Earlier rounds` history when `ROUND` is 1; when `ROUND > 1` add them per **Same-PR refresh** below.

## Seven content rules (numbered 1–7, verbatim in the SKILL.md subsection)

1. **A must-check is a human judgment** — behavior, wording, scope, or risk acceptance. Mechanical facts (grep results, exit codes, link validity) are Evidence rows and are never re-asked.
2. **Sources only** — spec.md user-story acceptance scenarios (`Then` becomes “You should see”; its negation becomes “Fail if”), plan test flows, `quickstart.md`, implement summary (on change PRs the implement summary means the change report and the task description), or tester manifest. Never invent checks, expectations, or time estimates.
3. **Cap and extras** — aim for at most 3 must-checks (`k ≤ 3`). Every other human-judgment item appears under `**Also needs your judgment (<m>):**` whenever more than three human-judgment items exist (`m > 0`), numbered continuing from the must-checks (`k+1` … `k+m`) so `<check#>` can name any item in either list; never omit them and never call them “Optional”. When more than 3 items exist, say so in the ship `SUMMARY` as a splitting signal; do not re-split at ship time. `**Optional dig:**` holds only items already proven by an Evidence row and may be empty.
4. **Links** — deep links use `/blob/<head-sha>/<path>?plain=1#L<n>` and point at the current head SHA; regenerate every link on each ship, the same way the manifest SHA is restamped.
5. **Plain language** — no internal IDs (`FR-*`, `SC-*`, `TF-*`, `US*`, `U*`), no shell commands, no “open file X and check A, B, C” reading lists.
6. **UI/app changes** — include the preview URL, seeded test account, and expected screen in plain words; inline small screenshots only where validation-layer allows it.
7. **No task-list checkboxes** — no task-list checkboxes in the PR body; body refreshes would wipe them, and the human's state is their reply.

## Same-PR refresh (in the SKILL.md subsection)

Rewrite the block for the new head; never open a second PR. The heading carries the **current** `ROUND` — it increments only on a UAT fail, so a refresh after pr-review stays in the same round — and every `/blob/<head-sha>/…` link is regenerated on every refresh. When `ROUND > 1`, insert `**Changed since round <n-1>:** <1–2 lines>` as the first line inside `### UAT — round <ROUND>`, directly under the heading and before `What changed for you`, and put earlier rounds' findings, each with its resolution, in one collapsed `<details><summary>Earlier rounds</summary>…</details>` at the end of `## Walkthrough`; when `ROUND` is 1, include neither.

## UAT park and reply channel (SKILL.md, `### UAT park and reply`)

- The only accepted UAT answer channel is the operator's reply to the parent's UAT park message. PR comments are not read as UAT answers.
- The park message repeats PR URL, `ROUND`, “What changed for you”, the must-check titles and the titles of any **Also needs your judgment** extras (so the operator can name any check in `UAT FAIL <check#>`), and the reply grammar: `UAT PASS` / `UAT FAIL <check#>[,<check#>] — <note>`.
- `UAT PASS` runs the existing **Merge** procedure unchanged; `UAT FAIL …` runs the existing loop-back with findings and `ROUND + 1` unchanged. Any other reply gets one request from the parent for a pass/fail answer; the parent never guesses.
- Feature-path step 13 (`SKILL.md:593-597`) and change-path step 7 (`SKILL.md:621`) point to this section without duplicating the template.

## Pointing docs (link only, no template copy)

`AiNative/docs/systems/feature-loop.md` state table:

| Row | New note |
|---|---|
| `ship` (currently L239) | “Parent commits everything, pushes the branch, and opens a PR; feature/change PRs use the fixed-shape UAT block in speckit-orchestrate Ship / UAT (link text, target `../agents/speckit-orchestrate/SKILL.md#uat-block-feature-and-change-paths-only`); job PRs keep today's walkthrough. Automatic once validation passes (feature: critic PASS then tester PASS; change: tester PASS; job: `STATUS: ok`); `keep-local` opts out; workers never ship, on any path.” |
| `uat` (currently L241) | “Operator exercises the shipped PR and answers through the parent's UAT park message with the grammar and rules linked as speckit-orchestrate Ship / UAT (same `../agents/speckit-orchestrate/SKILL.md#uat-block-feature-and-change-paths-only` target). A pass runs the existing Merge procedure; a fail loops back on the same PR.” |

Remove “step-by-step human walkthrough” (L239) and “exact trigger/presentation policy is being refined” (L241). No other feature-loop edits.
