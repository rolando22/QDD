---
name: sky-assess-qa-evidence
description: 'Read-only assessment of whether supplied QA or Stage evidence proves a specific scenario. Use when the user asks if screenshots, video, logs, or database captures are sufficient or valid evidence. Do not execute tests, alter artifacts, publish, or change Jira.'
---

# Assess QA Evidence

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Contract

Audit the evidence against the scenario, not its visual polish. Apply
`references/evidence-contract.md` directly for ordinary assessments. Use the
packaged `qa_evidence_auditor` when the user explicitly requests an independent
assessment or the evidence will support QA/Stage promotion or Jira publication.
Remain read-only.

## Required Comparison

1. scenario and preconditions;
2. steps actually executed;
3. expected result;
4. observed result;
5. environment and candidate version;
6. entity, timestamp, and correlators;
7. continuity between the evidence and the claim.

Frontend evidence must show the completed visible path and terminal result. Backend-only QA/Stage
logs or database captures can qualify only when they directly show entity, result, environment, and
correlation time. Local evidence does not prove QA/Stage.

## Verdicts

- `PROVES`;
- `PARTIAL`;
- `DOES_NOT_PROVE`;
- `NOT_EVALUABLE`.

Return confirmed facts, inference, missing minimum evidence, and a
claim → evidence → coverage → gap matrix. Do not prepare a publishable block unless the case is
complete.

If the runtime has no agent support, execute the same contract inline and record
that no independent review was available only when that distinction matters to
the requested claim. Agent absence does not block normal assessment.

When composed by `sky-verify-change`, return the verdict internally without a readiness pause.
