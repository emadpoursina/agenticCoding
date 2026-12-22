# Contract: Evidence-lite (`## Evidence`) and split screenshot rule

**Canonical Evidence shape (only copy)**: `AiNative/docs/agents/speckit-orchestrate/SKILL.md`, new subsection `### Evidence shape` under `## Ship / UAT (parent only; job skips UAT)` (anchor `#evidence-shape`).

**Canonical split screenshot rule (only full statement)**: `AiNative/docs/systems/validation-layer.md`, `### Evidence hygiene` (currently L185–190; replacement for L189).

## Evidence shape (verbatim inside the SKILL.md subsection)

```markdown
## Evidence

**<N> flows at `<short-sha>` · tester <PASS|FAIL> · failed rows: <none | criterion names>**
<any inline screenshots allowed by `validation-layer.md`, directly under the summary line>

<details><summary>Full evidence table (<N> rows)</summary>

| Acceptance criterion | Flow name | Command | Exit code | Artifact path(s) | Commit SHA |
|---|---|---|---|---|---|
| … |

</details>

Bulky captures: CI artifact `<name>` (or URL).
```

**Rules to state alongside the shape**:

- `## Evidence` is mandatory and stays the **last** section; `## Walkthrough` and `## Evidence` keep their exact heading names and `Evidence never replaces the walkthrough.`
- The summary line uses only what the manifest and tester verdict already contain: row count (`<N> flows`), short SHA, tester `PASS|FAIL`, and the rows with a non-zero exit code listed by criterion text (`failed rows: none` when zero). It claims no per-row PASS/FAIL beyond that.
- The manifest table content and columns are unchanged (`Acceptance criterion | Flow name | Command | Exit code | Artifact path(s) | Commit SHA`) and sit inside `<details><summary>Full evidence table (<N> rows)</summary>`.
- **Open decision (resolved in [research.md](../research.md) R-1)**: the table stays inside `<details>`. pr-reviewer's evidence audit can cite `file:line` on the manifest row or PR `## Evidence` table row (`AiNative/docs/agents/pr-reviewer/prompts.md:173`, `SKILL.md:99`); the PR body is read raw via `gh pr view N` (`SKILL.md:66`) and the manifest in the working tree is an explicit input (`prompts.md:156-157`). No pr-reviewer rule forbids `<details>`.
- Inline small screenshots only where `validation-layer.md` allows it, placed directly under the summary line and above the collapsed table; public repos use CI artifact links only.
- With a missing, empty, or invalid manifest, behavior is unchanged: still include `## Walkthrough` and `## Evidence`, report `EVIDENCE: none`, and fabricate no summary. Under `## Evidence` write one plain line saying that no evidence manifest is attached — no summary line and no table.
- Keep the existing Ship compact-report fields (`SHIP`, `PR`, `WALKTHROUGH`, `EVIDENCE: included|none`, `SUMMARY`) unchanged.

## Split screenshot rule (verbatim replacement for validation-layer.md L189)

Current L189:

> - API captures MUST redact credentials and `Authorization` tokens before they are written; UI traces and screenshots can contain secrets, so they stay local/CI-only.

Replace with:

> - API captures MUST redact credentials and `Authorization` tokens before they are written; UI traces and videos can contain secrets, so they stay local/CI-only.
> - **Screenshots in PR `## Evidence` (split by repo visibility):** the parent determines the repo's visibility (`gh repo view --json visibility`). In a **private** repo, small PNG/JPEG screenshots (≤ 500 KB per image) may be inlined in PR `## Evidence` directly under the summary line only after the parent checks them for secrets. In a **public** repo, never inline screenshots; use CI artifact links only. Larger images and all traces and videos use CI artifact links.

State the full rule **only** in `validation-layer.md` § Evidence hygiene. Leave L187 (recommended ignores), L188 (bulky traces/videos), and L190 (orchestrator hygiene) unchanged.

## Pointing docs (agree with or point to the split rule)

| File (current lines) | Required change |
|---|---|
| `AiNative/docs/agents/speckit-orchestrate/SKILL.md` (L722–736, L744) | Replace the old “step-by-step human instructions” and “inline small PNG/JPEG screenshots that exist locally” prose with pointers to the UAT block / Evidence shape; use the phrase “inline small screenshots only where validation-layer allows it”. First-ship must include `## Walkthrough` and `## Evidence`, `EVIDENCE: none` on unusable manifest, “Do not wait for CI to finish before opening the PR”, and “Evidence never replaces the walkthrough.” Same-PR refresh at L744 points to the refresh rule. |
| `AiNative/docs/agents/_skills/test-execution/SKILL.md:71` | Keep API redaction and trace/video local/CI-only wording; remove the blanket “screenshots stay local/CI-only” contradiction and add a relative Markdown link to `../../../systems/validation-layer.md#evidence-hygiene` with text “validation-layer.md § Evidence hygiene” so screenshots follow the split rule. |
| `specs/001-pivs-evidence-bundle/spec.md:159` (FR-007) | Replace “inline small screenshots” with “inline small screenshots where validation-layer allows (private repos only)”. Keep FR-007 and SC-005 (`:187`) requiring both `## Walkthrough` and `## Evidence` and keeping Walkthrough mandatory/unchanged. Do not edit other lines of this file. |
| `AiNative/CHANGELOG.md` (L29–32, `### Changed` under `## [Unreleased]`) | Add one bullet after L32 describing the fixed-shape UAT block, Evidence-lite summary/table-in-`<details>`, and split screenshot rule. No version bump. |

## Preserved contract checks

- `## Walkthrough` and `## Evidence` are both mandatory, heading names unchanged, Evidence never replaces Walkthrough (`specs/001-pivs-evidence-bundle/spec.md:159`, `:187`; `SKILL.md:722-736`).
- Manifest columns/content unchanged; evidence gitignore unchanged; `EVIDENCE: included|none` compact report unchanged (`SKILL.md:749-762`; `feature-loop.md:316-318`).
- No new scripts, CI jobs, hosting, or PR-template files.
