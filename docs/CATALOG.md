# Catalog and glossary

This document is the functional inventory of QDD Sky. The published names are
the flat names installed in each runtime. Domain folders only organize the
source repository.

## Package types

| Type | Meaning |
|---|---|
| Workflow | Orchestrates a complete common use case and ends in an observable state. |
| Capability | Executes one bounded public intent and ends without escalating to a workflow. |
| Agent | Reviews the result of its owning capability in read-only mode, either manually or at an assurance gate. |
| Reference | Knowledge, procedure, contract, or strategy without a separate public intent. |
| Script | Packaged deterministic mechanics. The capability retains judgment and authority rules. |
| Optional | Explicit operation that no core component installs or activates. |

## Workflows

| Name | Purpose | Common terminal state |
|---|---|---|
| `sky-take-ticket` | Takes an authorized ticket or fix from confirmed scope through branches, implementation, review, validation, commits, push, and real MRs. | `MR_READY` |
| `sky-investigate-issue` | Investigates a local or runtime symptom in read-only mode up to the last confirmed boundary, defensible cause, or missing evidence. | `INVESTIGATED` or `BLOCKED` |
| `sky-verify-change` | Selects and runs the minimum sufficient test for a local, local-to-QA, QA, or Stage candidate. | `PASS`, `FAIL`, or `BLOCKED` |
| `sky-prepare-release` | Reconciles and prepares artifacts for an already verified release. It publishes tags or documentation only with exact authority. | `RELEASE_READY` or `TAG_PUBLISHED` |

## Delivery and code

| Capability | Purpose | Maximum effect |
|---|---|---|
| `sky-refine-ticket` | Reads a ticket and evaluates scope, criteria, ambiguity, complexity, and contract risk. | Read-only |
| `sky-plan-change` | Produces an implementable technical plan with repositories, contracts, order, and validation. | Local artifact only when justified |
| `sky-create-ticket-branch` | Creates a local ticket branch from a confirmed base without touching unrelated work. | Local Git |
| `sky-reconstruct-ticket-branch` | Reconstructs the net ticket delta on a clean base when history is mixed. | Local Git |
| `sky-implement-change` | Changes production code within an already defined scope. | Local files |
| `sky-write-code-tests` | Adds focused tests without implicitly changing production behavior. | Local tests and helpers |
| `sky-run-local-validation` | Runs one consolidated gate with build or typecheck, focused checks, tests, and an applicable smoke test. | Local execution |
| `sky-review-code-change` | Reviews a diff for correctness, architecture, contracts, types, security, and regressions. | Read-only |
| `sky-explore-code` | Locates and explains code or a bounded flow without modifying it. | Read-only |
| `sky-trace-contract` | Traces producer, payload, transport, consumer, persistence, and side effect across boundaries. | Read-only |
| `sky-find-gitlab-repo` | Resolves GitLab projects and local checkouts by name, URL, or identifier. | Read-only remote and local |
| `sky-clone-gitlab-repo` | Clones an already resolved GitLab project to an explicit destination. | Local checkout |
| `sky-commit-changes` | Creates a local commit from an intentional staged scope. | Local Git |
| `sky-push-branch` | Publishes one exact source branch and verifies its remote SHA. | Remote Git, never a protected branch |
| `sky-create-mr` | Creates and reads back a real MR. It composes the source-branch push when required. | Remote GitLab, never merge |

## QA

| Capability | Purpose | Maximum effect |
|---|---|---|
| `sky-plan-tests` | Selects strategies and cases by surface, risk, environment, and observable effect. | In-context plan or justified artifact |
| `sky-run-tests` | Runs selected cases or suites and normalizes `PASS`, `FAIL`, `BLOCKED`, and `NOT_RUN`. | Authorized test side effect |
| `sky-verify-deployment` | Compares the expected identity with deployed artifacts. | Read-only runtime |
| `sky-assess-qa-evidence` | Determines whether screenshots, video, logs, or other artifacts prove the declared scenario. | Read-only |
| `sky-publish-qa-evidence` | Publishes evidence with a `PROVES` verdict and an approved payload to the exact Jira issue. | Approved Jira write |
| `sky-create-test-pnr` | Creates a controlled synthetic reservation in QA or Stage using an allowlisted host and no payment. | Authorized non-PROD mutation |

Unit, component, HTTP and contract, browser, async, persistence, and runtime are
strategies used by `sky-plan-tests` and `sky-run-tests`. They are not separate
capabilities.

## Runtime and investigation

| Capability | Purpose | Maximum effect |
|---|---|---|
| `sky-inspect-k8s-workload` | Inspects status, events, images, and logs for non-PROD workloads. | Read-only Kubernetes |
| `sky-query-dynatrace` | Generates or executes focused DQL using explicit correlators and time windows. | Read-only Dynatrace |
| `sky-trace-rabbitmq` | Traces publisher, exchange, binding, queue, consumer, ACK or NACK, DLQ, and immediate effect. | Read-only code or broker |
| `sky-triage-sabre` | Classifies SABRE, SWS, host, session, token, timeout, or functional response evidence. | Read-only |

## Release

| Capability | Purpose | Maximum effect |
|---|---|---|
| `sky-write-release-notes` | Produces local release notes backed by current Jira and GitLab evidence. | Local artifact |
| `sky-create-release-branch` | Builds a local release branch from an explicit base and manifest. | Local Git |
| `sky-update-release-metadata` | Updates changelog, version, and lockfile without reserializing unrelated content. | Local files |
| `sky-manage-release-tag` | Verifies, creates, or publishes one tag. A rewrite requires exact refs, backups, and approval. | Authorized local or remote Git tag |
| `sky-verify-release` | Verifies manifest, content, metadata, topology, peeled refs, MR, and current pipelines. | Read-only local and remote |
| `sky-write-deploy-doc` | Writes a local deploy document only for a complex handoff or explicit request. | Local artifact |
| `sky-publish-confluence-document` | Publishes a final document to an approved Confluence page and destination. | Approved Confluence write |
| `sky-link-release-doc-in-jira` | Links a published documentation URL to an exact Jira Release or issue. | Approved Jira write |

## Assurance and documentation

| Capability | Purpose | Maximum effect |
|---|---|---|
| `sky-audit-tech-debt` | Audits local technical debt with evidence and explicit prioritization. | Read-only |
| `sky-audit-gitlab-vulnerabilities` | Queries the paginated GitLab vulnerability ledger and its coverage. | Read-only GitLab |
| `sky-document-repository-architecture` | Creates or updates architecture documentation for an explicit repository using direct evidence. | Local artifact |
| `sky-jira-report` | Generates a current Jira sprint, workload, blocker, epic, or executive status report. | Read-only Jira |
| `sky-write-postmortem` | Writes a local blameless postmortem for a resolved incident. | Local artifact |

## Packaged agents

| Agent | Owning capability | Automatic gate |
|---|---|---|
| `contract_trace_auditor` | `sky-trace-contract` | High-risk contract or multi-repository change, after the primary trace. |
| `qa_evidence_auditor` | `sky-assess-qa-evidence` | QA or Stage evidence intended for promotion or Jira publication. |
| `release_evidence_auditor` | `sky-verify-release` | High-risk tag publication, tag rewrite, or multi-repository release, after fresh evidence is collected. |

Agents also support manual invocation. They do not select themselves, mutate
state, publish content, create routine artifacts, or become a prerequisite for
using their capability.

## Optional packages

| Package | Purpose | Activation |
|---|---|---|
| `sky-rebuild-tag-chain` | Rebuilds a historical tag chain using semantic manifests and verifiable backups. | Explicit selection under `optional/advanced/` |
| `sky-create-html-explainer` | Creates and validates a local, responsive, self-contained HTML document. | Explicit selection under `optional/html/` |

## Tool resolution

1. Use the available native MCP or connector for the integration.
2. Use CLI or API for a deterministic operation that the connector does not expose.
3. Use a browser only when the primary integration cannot produce the required visual evidence.
4. Return `BLOCKED`, `UNVERIFIED`, or `NOT_EXECUTED` when access is missing. Never invent evidence.
