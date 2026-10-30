# Use cases

## Selection rule

Use a workflow for the complete common outcome. Use a capability when the
request limits the operation. A capability ends after its intent and never
activates a workflow.

Readiness is an internal evaluation. In automatic mode, the workflow continues
without asking for confirmation between steps covered by the original intent.
This also covers explicitly requested implementation from a supplied plan.
`--dry-run` stays read-only, and manual mode retains its two grouped pauses.
New material scope or separately governed actions still require authority.
It stops only for a material decision that cannot be inferred, an unauthorized
irreversible action, or indispensable access or evidence.

Do not create intermediate documents by default. Persist a plan or handoff only
for multi-repository work, contract risk, a real handoff, or an explicit request.

## Take a ticket

```text
Usuario: "Toma VC-1234 y deja el MR listo."
Entrada: sky-take-ticket
```

`"Toma VC-1234 y deja el MR listo en modo low-budget"` usa el mismo workflow
y entrega el mismo MR con menos exploración opcional. También se puede guardar
`budget_mode: low` en `.sky-ai/preferences.md`; la complejidad real del cambio
sigue definiendo las comprobaciones obligatorias.

The workflow uses refinement only when there is real ambiguity and persists a
plan only when the artifact rule applies. For a runtime bug, it investigates the
environment with read-only capabilities before editing. It then creates the
branch, implements the change, writes focused tests, traces affected contracts,
reviews and corrects the diff, runs one consolidated final validation, commits,
pushes, and creates an MR for each required repository. It ends in `MR_READY` or
`BLOCKED`. It does not run acceptance QA or prepare a release.

Direct requests do not expand:

```text
"Solo revisa el diff."              → sky-review-code-change
"Ejecuta solo la validación local." → sky-run-local-validation
"Crea el MR con esta rama."         → sky-create-mr
"Traza este campo entre repos."     → sky-trace-contract
"Prepara el Step regular de deploy." → sky-create-jira-deploy-step
"Revisa el acceso npm de este repo."  → sky-check-npm-registry-auth
```

## Investigate an issue

```text
Usuario: "Investiga por qué este registryId no llegó al subscriber en QA."
Entrada: sky-investigate-issue
```

The workflow preserves environment, time window, and correlators. It selects
Kubernetes, Dynatrace, RabbitMQ, SABRE, code, or contract evidence based on the
last provable hop. It is read-only and ends in `INVESTIGATED` or `BLOCKED`.

Direct capabilities:

```text
"Inspecciona este workload de Kubernetes." → sky-inspect-k8s-workload
"Busca logs de este registryId en TSTS sin kubectl." → sky-query-grafana
"Dame DQL para este trace_id."              → sky-query-dynatrace
"Traza esta routing key."                   → sky-trace-rabbitmq
"Clasifica este error de SWS."              → sky-triage-sabre
```

An investigation may recommend `sky-take-ticket`, but it does not implement a
fix. Restart, replay, rollback, configuration changes, and publication require a
separate intent.

## Verify a change

```text
Usuario: "Verifica VC-1234 en QA e indica si está lista para Stage."
Entrada: sky-verify-change
```

The workflow:

1. verifies the deployed identity;
2. selects the minimum sufficient strategy;
3. persists a plan only when justified;
4. runs the authorized cases;
5. collects only the runtime evidence required for backend or async behavior;
6. assesses promotion evidence;
7. publishes only with explicit approval.

It keeps three independent states:

```text
Ejecución: PASS | FAIL | BLOCKED | NOT_RUN
Evidencia: PROVES | PARTIAL | DOES_NOT_PROVE | NOT_EVALUABLE
Jira: NOT_REQUESTED | PENDING | DONE
```

`DEPLOYED_MISMATCH` and `UNVERIFIED` block remote tests. An executed `FAIL`
with an unknown cause hands its evidence to `sky-investigate-issue`; a
demonstrated actionable defect hands the QA iteration to
`sky-fix-qa-findings`. That workflow delegates production implementation and
focused test creation to separate capabilities, reviews and validates both,
then returns `RETEST_READY` with the failed case and targeted regression set.
`sky-verify-change` re-verifies the corrected candidate and executes that set.
Another QA `FAIL` starts the next correction iteration. A `BLOCKED` result
returns to the missing precondition.

Direct capabilities:

```text
"Solo genera los casos."                 → sky-plan-tests
"Ejecuta TC-01 y TC-03."                 → sky-run-tests
"¿Estas capturas prueban el caso?"       → sky-assess-qa-evidence
"Publica la evidencia aprobada."         → sky-publish-qa-evidence
"¿Qué imagen está desplegada?"           → sky-verify-deployment
"Crea un PNR sintético en QA."            → sky-create-test-pnr
"Crea un PNR pago en QA."                 → sky-create-test-pnr → sky-run-tests
```

A test plan that requires a PNR does not authorize its creation. The capability
requires an explicit QA, TSTS or Stage environment, an allowlisted host, future dates,
and synthetic data. A paid-PNR request also authorizes one non-Prod DeUna payment,
with departure strictly more than 15 days away; the CLI stops before payment and
the capability composes `sky-run-tests` for that step.

## Prepare a release

```text
Usuario: "Prepara la release v2.4.0 con estos tickets verificados."
Entrada: sky-prepare-release
```

The workflow consumes verification evidence, reconciles repositories and
tickets, prepares notes, branch, metadata, and tag when authorized, and verifies
inclusions and exclusions. It does not run QA or deploy. It ends in
`RELEASE_READY`, `TAG_PUBLISHED`, or `BLOCKED`.

A request that also names the final document and exact destination may compose a
Confluence publication or Jira link. "Prepara la release" alone does not
authorize those writes.

Open contract risk, a `FAIL` or `BLOCKED` result, or an unknown candidate
identity blocks release preparation. After an external deploy, use
`sky-verify-deployment` and then `sky-verify-change` in the target environment.

## Jira publication

The phrase "Publica esta evidencia en VC-1234" authorizes that exact write when
the evidence already has a `PROVES` verdict. The publication:

- uses only the related User Story or Bug/Error;
- contains `Escenario`, `Pasos`, `Resultado`, and `Evidencia`;
- embeds media inline;
- reads the comment back through the primary integration;
- never changes Jira status.

An ambiguous request such as "Adjúntalo donde corresponda" does not identify the
target and content, so it returns `BLOCKED`.

## Durable cross-repository flow documentation

Use the dedicated capability only when the user explicitly requests a persistent flow document:

```text
"Documenta el flujo de Payment Link corporativo de punta a punta."
    → sky-document-cross-repository-flow

"Actualiza el mapa del flujo de fulfillment con la implementación actual."
    → sky-document-cross-repository-flow
```

The artifact is stored once under
`docs/knowledge-source/flows/<owner-domain>/<flow-id>.md`. Repository-specific architecture remains
in `docs/knowledge-source/SkyDocs`; a chat-only explanation remains with `sky-explore-code`. No
workflow or scheduler creates or refreshes flow documents implicitly.

## Optional local deliverables

These are standalone capabilities selected explicitly; no QDD workflow installs
or activates them:

```text
"Crea un HTML autocontenido con este flujo."       → sky-create-html-explainer
"Empaqueta los resultados de este spike."          → sky-package-spike-deliverable
"Crea una presentación con esta evidencia."        → sky-create-presentation
"Haz una explicación ilustrada de este proceso."   → sky-create-illustrated-explainer
"Reconstruye esta cadena histórica de tags."       → sky-rebuild-tag-chain
```
