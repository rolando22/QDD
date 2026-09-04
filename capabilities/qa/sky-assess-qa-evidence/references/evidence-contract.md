# Contrato de evaluación de evidencia QA

Apply this contract to the stated scenario and supplied artifacts. Evidence is sufficient only when
it connects all of:

```text
candidate + environment + scenario + executed steps + observed result + entity/time
```

## Evaluation rules

1. The candidate identity and environment must be visible or independently corroborated with
   current evidence.
2. The evidence must show the stated case, not a similar case or an unexecuted variant.
3. The actual steps and preconditions must be continuous with the observed terminal result.
4. Frontend evidence must show the completed visible path and terminal result.
5. Backend-only QA/Stage evidence may use a real runtime-log or database capture only when it
   directly shows the executed entity, result, environment, and correlation time.
6. Correlate multiple surfaces by stable identifier and timestamp. Similar-looking data is not a
   match.
7. A media file is `PRESENTE` only after verifying that it exists and shows the executed test and
   observed functional result.
8. Evidence from local, another environment, or another candidate never proves QA/Stage for the
   requested candidate.

## Verdicts

- `PROVES`: every material claim is directly covered and no required continuity is missing.
- `PARTIAL`: at least one material claim is directly covered, but a named minimum proof remains.
- `DOES_NOT_PROVE`: the artifacts are readable but contradict the claim, show another
  candidate/environment/scenario, or do not show the required result.
- `NOT_EVALUABLE`: the artifacts are unavailable/unreadable or the scenario, expected result,
  environment, or candidate is too incomplete to assess.

Visual-evidence presence is separate from the verdict:

- `PRESENTE`: a qualifying real photo/video was verified.
- `PENDIENTE`: no qualifying media was verified.

`PRESENTE` does not imply `PROVES`, and `PASS` execution does not imply either value.

## Exact assessment output

Return these sections in this exact order:

```markdown
## Veredicto

**Veredicto de evidencia:** [PROVES / PARTIAL / DOES_NOT_PROVE / NOT_EVALUABLE]
**Evidencia visual:** [PRESENTE / PENDIENTE]

## Confirmado

- [...]

## Inferencia

- [...]

## Evidencia mínima faltante

- [...]

## Matriz de cobertura

| Afirmación | Evidencia | Cobertura | Brecha |
| --- | --- | --- | --- |
| [afirmación exacta del escenario] | [artefacto y observación directa] | [TOTAL / PARCIAL / NULA / NO EVALUABLE] | [ninguna o prueba mínima faltante] |
```

The matrix is mandatory and has exactly the columns `Afirmación`, `Evidencia`, `Cobertura`, and
`Brecha` in that order. Include one row per material claim: candidate/environment, preconditions,
executed steps, terminal functional result, and entity/time correlation when applicable. Do not
combine unrelated claims into one row.

When the verdict is `PROVES`, write `Ninguna.` under `Evidencia mínima faltante`. When no inference
is needed, write `Ninguna.` under `Inferencia`. Never omit either section.

## Non-proof examples

- builds, deploys, tags, source code, or automated summaries alone;
- loading, timeout, or blank screens for an intended successful path;
- unrelated logs or database records;
- one normal case used to claim unexecuted variants;
- local evidence presented as QA/Stage;
- filenames, attachment IDs, paths, or links without verified visual content;
- a successful deployment used as proof of business behavior.

## QA/Stage data boundary

When the artifact and target are confirmed QA or Stage, preserve the functional test data visible
in the supplied evidence. PNRs, registry and booking identifiers, synthetic passenger/contact
values, routes, dates, markets, amounts, prices, documented test instruments, test-only
credentials, and case-relevant payload fields are non-production test data by default. Do not
classify them as real PII or production payment data from their shape, and do not redact, blur,
crop, replace, or downgrade the assessment or source artifact solely to hide them.

Protect data proven to belong to Prod or a real person/customer. If the environment or data origin
cannot be established, record that exact uncertainty as missing evidence rather than silently
censoring the artifact. Explicit local persistence and external-publication authority follow the
loaded data-authority standard.
