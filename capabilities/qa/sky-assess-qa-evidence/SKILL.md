---
name: sky-assess-qa-evidence
description: 'Decide whether supplied screenshots, video, logs, or database captures prove a declared QA or Stage scenario. Use when completed test artifacts need assessment before promotion or Jira evidence publication. Do not execute tests, modify artifacts, generate the QA execution summary, or publish externally.'
allowed-tools: Read
---

# Assess QA Evidence

## Operating Contract

Perform a read-only assessment of one stated scenario against its supplied
artifacts. Execution status, visual-evidence presence, evidence sufficiency,
deployment identity, and Jira publication are independent dimensions. Never
turn `PASS` into `PROVES`, and never modify the evidence to improve its verdict.

The execution owner `sky-run-tests` writes `TC-XX.md` and the consolidated
`summary.md`. This capability returns only the assessment defined below.

## Reference Loading

Before assessment, read `references/evidence-contract.md` completely. Then load
the data-authority standard from the first path that exists:
`../../../docs/standards/data-authority.md` in the source tree or
`../_qdd-docs/standards/data-authority.md` in a flat installation. Inspect the
supplied artifacts only after both contracts are loaded.
Preserve its verdict vocabulary, section order, field labels, coverage states,
matrix columns, missing-evidence rules, and sensitive-data boundary exactly.

## Invocation

- Argument hint: `<path-to-results-dir>`

```text
/sky-assess-qa-evidence <path-to-results-dir>
```

The input must identify, directly or through a result artifact:

- candidate SHA, tag, image, or version;
- environment;
- scenario, preconditions, executed steps, and expected result;
- observed result;
- evidence paths or supplied artifacts;
- entity and correlation time when the proof spans several surfaces.

If a material input or artifact is unavailable, do not ask the executor to
invent it. Apply `NOT_EVALUABLE` or the narrower non-proof verdict required by
the contract and name the smallest missing proof.

## Procedure

1. Read the declared scenario and every supplied artifact without executing the
   case, changing files, querying mutable state, or publishing anything.
2. Verify candidate and environment independently. Local evidence never proves
   QA or Stage, and another candidate never proves the requested candidate.
3. Trace continuity from preconditions through executed steps to the terminal
   observed result. Correlate multiple surfaces only by stable identifiers and
   timestamps.
4. Verify visual media content, not only its filename, path, attachment record,
   or connector response. Apply the backend-only QA/Stage rule from the
   contract when there is no user-visible functional screen.
5. Classify each material claim and choose exactly one verdict:
   `PROVES`, `PARTIAL`, `DOES_NOT_PROVE`, or `NOT_EVALUABLE`.
6. Return the exact assessment output inline. Do not create or overwrite
   `summary.md`, a result file, Jira evidence, or another durable artifact.

## Assurance Gate

For evidence intended to support QA/Stage promotion or Jira publication, invoke
the packaged read-only `qa_evidence_auditor` when the runtime supports packaged
agents. Give it the complete proposed assessment, the same scenario and
artifacts, and the owner contract. It audits whether that proposed assessment is
supported; it does not produce a second assessment or replace the owner's
verdict. If the runtime does not expose the agent, apply the same audit criteria
inline and state that independent agent review was unavailable.

`GAPS_FOUND` or `NOT_EVALUABLE` blocks a proposed `PROVES` until the exact
contradiction or missing artifact is resolved. `CLEAR` confirms only that the
proposed assessment is supported by the supplied bundle. The agent never
executes tests, edits artifacts, writes Jira, changes the primary output format,
or authorizes promotion.

## Output

Return only the exact block from `references/evidence-contract.md`, beginning
with `## Veredicto` and ending with `## Matriz de cobertura`. Include one matrix
row per material claim and retain the exact columns:

```markdown
| Afirmación | Evidencia | Cobertura | Brecha |
| --- | --- | --- | --- |
```

When the verdict is `PROVES`, write `Ninguna.` under
`Evidencia mínima faltante`. When no inference is needed, write `Ninguna.`
under `Inferencia`. Never add a second summary format or a publication action.
