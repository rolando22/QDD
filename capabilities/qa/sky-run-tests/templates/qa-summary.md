# QA Summary - [Feature Name]

Epic: [EPIC-KEY]
Environment: [local / qa / stage / prod]
Risk level: [permissive / moderate / conservative]
Date: [YYYY-MM-DD from latest TC]
Base URL: [from TCs]
Tool: [browser / curl / mixed]
Total TCs: N (X executed, Y omitted by environment)

## Stats

PASS: X · FAIL: Y · OBSERVATION: Z · PENDING MANUAL: W · BLOCKED: B · ERROR: E · OMITTED: O

QDD PASS: X · QDD FAIL: Y · QDD BLOCKED: Z · QDD NOT_RUN: W

JIRA DONE: J · JIRA PENDIENTE: P · JIRA NO SOLICITADA: N

## Results Table

| ID | Group | Description | Tool | Execution status | Normalized QDD execution | Visual evidence | Defect | Jira evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-01 -> TC-01.md | [Group] | [Description] | curl/browser | PASS | PASS | PRESENTE / PENDIENTE | N/A | DONE / PENDIENTE / NO SOLICITADA |
| TC-02 -> TC-02.md | [Group] | [Description] | curl/browser | FAIL | FAIL | PRESENTE / PENDIENTE | [BUG-TC-02](BUG-TC-02.md) | DONE / PENDIENTE / NO SOLICITADA |
| TC-09 -> TC-09.md | [Group] | [Description] NO PROD | curl/browser | OMITTED BY ENVIRONMENT | NOT_RUN | PENDIENTE | N/A | NO SOLICITADA |

Regression report: [regression-report.md](regression-report.md) — Sin regresiones detectadas / Regresiones posibles / Regresiones confirmadas / Cobertura insuficiente

Test-data cleanup report: [rollback-report.md](rollback-report.md) — Ejecutada y verificada / Pendiente / Fallida / No aplica

Every demonstrated `FAIL` row links one `BUG-TC-XX.md`. In the real summary,
render every TC ID as a relative link to `TC-XX.md`. A file link proves only
that the artifact was produced; use its state and contents for the conclusion.

## Omitted by Environment

[Omit section if none. Explain that these cases are valid but not runnable in the selected
environment.]

| ID | Description | Marker | Enabled in |
| --- | --- | :---: | --- |
| TC-XX -> TC-XX.md | [Description] | NO PROD | local, qa |
| TC-YY -> TC-YY.md | [Description] | INFRA | local, qa with coordination |

## Blockers and Critical Observations

[Numbered list, or `No blockers identified.`]

## Manual Verification Pending

[Checklist with exact tool per environment, or `No manual pending items.`]

## Recommended Next Steps

[1-3 actions based on results.]

## Recommended Next Skill

- `sky-create-mr` when there are no blockers and the implementation is not yet
  represented by an MR.
- `sky-fix-qa-findings` when a demonstrated FAIL has actionable defect evidence
  and a correction iteration is authorized.
- `sky-investigate-issue` when the failed boundary or cause is still unknown.
- `sky-prepare-release` only when there are no blockers, the required visual evidence is present,
  and any requested Jira publication is `DONE`.
