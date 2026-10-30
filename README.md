# QDD Sky

Portable workflows, capabilities, and read-only assurance agents for Sky
development. Use a workflow for a complete common outcome. Use a capability for
one bounded operation. Every full installation packages the curated
[QDD Sky memory](docs/memory/qdd-sky.md) and its stable seed manifest. The
installation can import or update those learnings once in a verified native
memory destination chosen by the installer user: Codex, Claude, Engram, or
none. Codex submits native incorporation notes for background consolidation;
Claude writes its auto-memory topics and index. The provider owns
retrieval afterward, so QDD workflows add no recurring memory call or context.
Unsupported providers remain untouched and no parallel memory store is created.

## Principles

- `workflows/` orchestrates complete outcomes.
- `capabilities/` executes one bounded intent and stops.
- Deterministic operations run once at the correct stage.
- An explicit implementation request covers the selected steps of a supplied
  plan; automatic mode reuses that authority without per-step confirmations.
- Tests protect missing required behavior, concrete regressions, and changed
  contracts. Coverage gates come from the repository/CI, with no universal floor.
- Readiness is internal. It does not create routine pauses or approvals.
- Ticket delivery uses independent review, correction of supported findings,
  failed-case re-tests and final validation. Current review-loop evidence is
  required before publication or readiness; it does not certify functional QA.
- Results separate confirmed facts, inference, and missing evidence.
- Explicit output templates are compatibility contracts. Workflows preserve the
  exact format owned by their capability instead of summarizing or replacing it.
- Each integration uses its available MCP or native connector first. CLI/API
  covers missing deterministic operations. A browser is used only when the
  primary integration cannot produce required visual evidence.
- When a user-provided alternative exposes a reusable QDD gap, complete the
  task and proactively recommend the owning workflow, capability, agent
  contract, or shared rule to update. Applying that maintenance remains an
  explicit user decision.
- Jira, Confluence, and Google Docs writes require explicit approval.
- No personal path, credential, checkout, or tool is part of the contract.

## Language contract

- Skill instructions, agent contracts, and repository documentation use direct English.
- User-facing responses and generated artifacts use neutral Spanish unless the user requests another language.
- Code, commands, identifiers, exact system values, and required external field labels remain unchanged.

## Promoted workflows

| Workflow | Common use case | Terminal state |
|---|---|---|
| `sky-take-ticket` | Deliver a ticket or delegated change through a real MR | `MR_READY` |
| `sky-investigate-issue` | Trace a symptom to a cause, boundary, or missing evidence | `INVESTIGATED` or `BLOCKED` |
| `sky-verify-change` | Select and run risk-based verification | `PASS`, `FAIL`, or `BLOCKED` |
| `sky-prepare-release` | Prepare and verify release artifacts | `RELEASE_READY` or `TAG_PUBLISHED` |
| `sky-fix-qa-findings` | Classify QA findings, apply authorized fixes, and return the exact focused re-test set to verification | `RETEST_READY`, `PARTIAL`, `BLOCKED`, or `FAILED` |

`sky-take-ticket` is the default path for features, bugs, and implementation
tasks. A bounded request such as "review only this diff", "run this smoke test",
or "create the MR" invokes the matching capability and does not continue into a
workflow.

Automatic mode does not create routine `refinement.md`, `plan.md`, or
intermediate handoff files. Persist an artifact only for multi-repository or
contract risk, a real handoff, an explicit request, or the required local
review-loop record and its evidence. Do not generate one document per stage.

## Capability catalog

### Delivery and code

`sky-refine-ticket`, `sky-plan-change`, `sky-generate-technical-spec`,
`sky-perfect-ui`, `sky-microfrontends`, `sky-create-ticket-branch`,
`sky-reconstruct-ticket-branch`, `sky-implement-change`,
`sky-implement-mobile-change`, `sky-iterate-local-findings`,
`sky-write-code-tests`, `sky-run-local-validation`, `sky-run-local-microfrontend`,
`sky-review-code-change`, `sky-publish-mr-review`, `sky-explore-code`, `sky-trace-contract`,
`sky-find-gitlab-repo`, `sky-clone-gitlab-repo`, `sky-commit-changes`,
`sky-push-branch`, and `sky-create-mr`.

Changes prepared on main/QA use a bounded TSTS impact check based on the
candidate diff, shared code paths and relevant environment contracts. APIM is
checked only when the changed flow uses it. Historical reconciliation is a
separate one-time, repository-scoped review.
TSTS findings are scoped follow-ups and do not block QA/Stage delivery unless
TSTS acceptance is explicitly requested or the same contract also breaks the
in-scope target.

### QA

`sky-plan-tests`, `sky-run-tests`, `sky-run-mobile-app`,
`sky-assess-qa-evidence`, `sky-publish-qa-evidence`,
`sky-verify-deployment`, and `sky-create-test-pnr`.

### Runtime

`sky-inspect-k8s-workload`, `sky-query-grafana`, `sky-query-dynatrace`,
`sky-trace-rabbitmq`, and `sky-triage-sabre`.

### Release

`sky-write-release-notes`, `sky-implementation-doc`, `sky-create-release-branch`,
`sky-update-release-metadata`, `sky-manage-release-tag`,
`sky-verify-release`, `sky-manage-jira-release`,
`sky-create-jira-deploy-step`, `sky-write-deploy-doc`,
`sky-publish-confluence-document`, and `sky-link-release-doc-in-jira`.

The deploy Step capability keeps its Jira description limited to the compact
repository/tag table and links only explicit or release-confirmed tickets as
idempotent Jira `Relates` work after exact approval.

### Assurance and documentation

`sky-audit-tech-debt`, `sky-audit-gitlab-vulnerabilities`,
`sky-seed-native-memory`, `sky-consult-knowledge-source`,
`sky-document-repository-architecture`, `sky-document-cross-repository-flow`,
`sky-jira-report`, and `sky-write-postmortem`.

After a material implementation change, QDD proposes an architecture refresh.
An explicitly requested `--github-pr` publishes the selected architecture
document from the QDD source repository. A confirmed PCI repository receives a
final reminder about the separate CAB documentation required for its PCI flow.

See [docs/CATALOG.md](docs/CATALOG.md) for the Spanish operational glossary of
responsibilities, boundaries, handoffs, agents, and optional packages.

## Examples

```text
Toma VC-1234 y deja el MR listo.
Toma VC-1234 y deja el MR listo en modo low-budget.
Investiga por qué el PNR ABCDEF no llegó al subscriber en QA.
Verifica este cambio local con las dependencias de QA.
Ejecuta solo las pruebas de contrato para este diff.
Inspecciona los logs de Kubernetes para bookingId 123.
Documenta el flujo de Payment Link corporativo de punta a punta.
Prepara la release v2.4.0 sin publicar documentación.
```

The skill follows these English instructions and returns the result in neutral
Spanish by default.

## Complexity

Budget is separate from complexity. Say "modo low-budget" for one request or
set `budget_mode: low` in the workspace's private `.sky-ai/preferences.md` to
prefer fewer optional reads and repeated checks. QDD still completes the
requested outcome and keeps required contract, review, validation, and
publication gates. The exact route is in
[`docs/standards/budget-mode.md`](docs/standards/budget-mode.md).

- **Low:** one repository, no external contract. Implement, review, run one
  final validation, and create the MR.
- **Medium:** more than one boundary or one known integration. Use an explicit
  plan, focused tests, and the relevant smoke test.
- **High:** HTTP, RabbitMQ, shared persistence, multiple consumers, or multiple
  repositories. Trace the full contract, define safe order, collect evidence
  for each boundary, and keep a durable handoff when required.

## Adaptive QA

Unit, component, HTTP/contract, browser, async, persistence, and runtime are
composable strategies. They are not mandatory layers or separate skills. A
local PASS is not a QA PASS. A correct deployment is not functional proof.

Verification keeps three independent dimensions:

- execution: `PASS | FAIL | BLOCKED | NOT_RUN`
- evidence: `PROVES | PARTIAL | DOES_NOT_PROVE | NOT_EVALUABLE`
- Jira publication: `NOT_REQUESTED | PENDING | DONE`

## Installation

The source is grouped for maintainability and installed as flat runtime
packages. The prompt in [INSTALL.md](INSTALL.md) can install one workflow and
its dependencies or selected capabilities. With no selection, it installs all
five workflows and their core closure. It shows the diff, preserves unrelated
skills, materializes the embedded architecture source, `.env.defaults`, and
workspace preferences, and installs packaged agents when supported.

For a prebuilt installation instead, `scripts/build_plugins.py` applies the same
flattening rules mechanically and publishes the result to the `release` branch,
installable by Claude Code, Codex, and OpenCode from one root. Complete the
memory step with `sky-seed-native-memory plan`: choose Codex, Claude, Engram,
or none and approve the resolved destination. The plugin manager copies the
packages; it does not make this choice or silently import memory. See
[Choose the memory destination](INSTALL.md#choose-the-memory-destination).

## Requirements

Versioned `.env.defaults` contains shared non-secret configuration. Each
capability declares only the integrations it uses. Credentials and authenticated
sessions come from the runtime. See
[docs/REQUIREMENTS.md](docs/REQUIREMENTS.md).

### Requirement matrix

| Capabilities | Requirement |
|---|---|
| `sky-seed-native-memory` | Python 3, packaged seed/manifest, and a selected native destination: Codex ad-hoc notes, Claude auto memory, or Engram MCP |
| `sky-refine-ticket`, `sky-jira-report` | Read-only Atlassian MCP |
| `sky-publish-qa-evidence`, `sky-create-jira-deploy-step`, `sky-publish-confluence-document`, `sky-link-release-doc-in-jira` | Atlassian MCP and explicit approval for exact content and destination |
| `sky-consult-knowledge-source` | Versioned `docs/knowledge-source/SkyDocs` tree installed at the declared relative runtime path |
| `sky-document-cross-repository-flow` | Versioned `docs/knowledge-source/flows` tree plus the local checkouts and repository-defined tools for every material hop |
| `sky-explore-code`, `sky-plan-change`, `sky-generate-technical-spec`, `sky-perfect-ui`, `sky-microfrontends`, `sky-implement-change`, `sky-implement-mobile-change`, `sky-iterate-local-findings`, `sky-write-code-tests`, `sky-run-local-validation`, `sky-review-code-change`, `sky-trace-contract`, `sky-audit-tech-debt`, `sky-document-repository-architecture` | Local checkout and repository-defined tools |
| `sky-run-mobile-app` | Mobile app checkout, platform simulator/emulator tooling, and a mobile-automation MCP; non-Prod app environments only |
| `sky-process-ticket-backlog` (optional advanced) | Everything `sky-take-ticket` requires, applied per backlog item |
| `sky-create-ticket-branch`, `sky-commit-changes`, `sky-reconstruct-ticket-branch`, `sky-create-release-branch`, `sky-update-release-metadata`, `sky-write-release-notes`, `sky-implementation-doc`, `sky-write-deploy-doc`, `sky-write-postmortem` | Local Git; Python 3 for deterministic metadata tools |
| `sky-find-gitlab-repo` | GitLab MCP; `glab`/API and `jq` fallback |
| `sky-clone-gitlab-repo`, `sky-push-branch`, `sky-create-mr`, `sky-publish-mr-review` | Remote Git; GitLab MCP or `glab` for MR operations; exact approval before MR comment publication |
| `sky-manage-release-tag`, `sky-verify-release` | Local and remote Git; exact refs and approval to publish |
| `sky-rebuild-tag-chain` (optional advanced) | Local and remote Git; manifests, recorded object/peeled SHA sources, and exact rewrite approval |
| `sky-plan-tests`, `sky-run-tests`, `sky-assess-qa-evidence` | Candidate identity and criteria; test runner, browser, or API as selected |
| `sky-verify-deployment`, `sky-inspect-k8s-workload` | Kubernetes MCP or `kubectl`, non-Prod context, and read-only access; Dynatrace only with explicit immutable identity |
| `sky-query-grafana` | Use an already configured read-only Grafana MCP when it can access the target; otherwise use the authorized browser through Azure SSO and, if presented, Cloudflare Access. Verify data source and environment filters before querying. |
| `sky-query-dynatrace` | Read-only Dynatrace MCP; browser/API only as a recorded fallback |
| `sky-trace-rabbitmq` | Code/configuration and read-only broker access when required |
| `sky-triage-sabre` | Available SWS/SABRE evidence; local reports preserve case-relevant Local/QA/Stage source evidence and credentials without a security gate |
| `sky-create-test-pnr` | Python 3, allowlisted QA/TSTS/Stage API and direct-registry hosts, exact authorization, and a private populated `.sky-ai/qdd.env` or verified configuration source; paid PNR also uses a verified non-Prod DeUna browser flow and the packaged synthetic instrument |
| `sky-audit-gitlab-vulnerabilities` | GitLab MCP or authenticated `glab` with vulnerability read access |

## Authority

- Jira, GitLab, Kubernetes, and Dynatrace reads are part of analysis when access exists.
- Jira, Confluence, and Google Docs writes require a preview and exact approval.
- Merge, deployment, Prod, restart, rollback, replay, payment, and tag rewrites are never inferred.
  An explicit QA/Stage payment-test request, including use of a supplied test instrument, is the
  required payment authority and does not trigger a second confirmation.
- `sky-take-ticket` includes a local commit, source-branch push, and normal MR because `MR_READY` is its contracted result.
- Manual mode groups two pauses. It does not pause between capabilities or create one Markdown file per step.

## Troubleshooting

- If a capability is missing, inspect the selected package's `dependencies.txt` and install its closure.
- Each skill must exist directly at `<runtime>/<skill-name>/`.
- For drift, show the affected package diff and reinstall only that destination.
- QA `BLOCKED` is not a bug. Check deployment, access, environment, and fixtures first.
- If configuration is missing, compare `.env.defaults` with `.sky-ai/qdd.env`, then inspect other
  available authorized sources before declaring a blocker. Runtime injection is the default for
  secrets, but local files and artifacts may use or persist them without warning or extra approval.
- Local, QA, and Stage functional data and test-only credentials are non-production test data. QDD
  preserves them intact in screenshots, logs, local reports, and exactly approved internal evidence.
- Security approval starts only at push, upload, or another remote write/publication not already
  authorized by the request. Local work, including local commits, is not security-gated.
- When an MCP lacks a required operation, record the missing capability before using the declared fallback.

## Agents

`contract_trace_auditor`, `qa_evidence_auditor`, `release_evidence_auditor`,
and `mobile_evidence_auditor` are packaged inside their owner capabilities. Invoke
them manually or through declared high-risk assurance gates. Capabilities also
work without multi-agent support. See
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Optional packages

Optional formats activate from the requested result (for example, "un HTML" or
"una presentación"), without requiring a skill name. Packaging findings as a
document or JSON does not require HTML or presentation generators. The current
plugin build keeps all existing packages available; a deterministic installer
with mandatory core and selectable extensions is tracked in
[issue #68](https://github.com/qurable/QDD-Sky/issues/68).

- `sky-audit-day` under `optional/qa/`: blind double-pass review over a Sky feature/fix/hotfix diff.
- `sky-mutation-test` under `optional/qa/`: ephemeral StrykerJS mutation testing for a Sky microservice.
- `sky-rebuild-tag-chain` under `optional/advanced/`: explicit exceptional tag-chain reconstruction.
- `sky-create-html-explainer` under `optional/html/`: local HTML with a reusable
  template and layout checker; content-driven composition, no prescribed visual style.
- `sky-package-spike-deliverable` under `optional/deliverables/`: packaged spike handoff.
- `sky-create-presentation` under `optional/presentations/`: local presentation deliverable.
- `sky-create-illustrated-explainer` under `optional/visual/`: illustrated local explainer.
- `sky-process-ticket-backlog` under `optional/advanced/`: iterate a supplied multi-ticket backlog through `sky-take-ticket` with isolation verification and one consolidated report.

## Documentation

- [Interactive presentation](https://qurable.github.io/QDD-Sky/presentacion/)
- [Contribution guide](https://qurable.github.io/QDD-Sky/#aporte=new-package)
- [Architecture](docs/ARCHITECTURE.md)
- [QDD Sky seed memory](docs/memory/qdd-sky.md)
- [QDD Sky seed manifest](docs/memory/qdd-sky.seed.json)
- [Output format contracts](docs/FORMAT_CONTRACTS.md)
- [Embedded knowledge source](docs/knowledge-source/README.md)
- [Operational glossary](docs/CATALOG.md)
- [Use cases](docs/USE_CASES.md)
- [Handoffs](docs/HANDOFFS.md)
- [Requirements](docs/REQUIREMENTS.md)
- [Integration setup](docs/INTEGRATIONS.md)
- [Contributing](CONTRIBUTING.md)
- [Security](SECURITY.md)
