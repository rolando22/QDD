---
name: sky-audit-tech-debt
description: 'Audit one declared Sky codebase scope for evidence-backed technical debt and prioritization. Use when checking hardcoded infrastructure, config drift, weak typing, missing or nonstandard tests, stale dependencies, or documentation gaps. Never modify code, install packages, lower thresholds, create Jira work, or query GitLab vulnerability state.'
---

# Tech Debt Audit - Sky Project

## Phase 1 - Scope

Resolve the exact repository and requested categories. Do not scan the whole workspace unless the
user explicitly asks for it. Read repository instructions, manifests, runtime/config patterns,
source, tests, CI thresholds, and architecture documentation before classifying a finding.

This is a read-only inventory. A finding is not authorization to fix code, update dependencies,
change lockfiles, publish a report, or create tickets.

## Phase 2 - Detect Debt

### Critical: Hardcoded Infrastructure

- unintended hostnames, cluster/namespace names, URLs, credentials, tokens, or environment-specific
  values in application code. Confirmed QA/Stage test-only values and exact local persistence
  explicitly requested by the user are not blockers solely because they resemble production
  secrets; assess their environment binding and scope;
- production fallbacks that silently activate when config is absent;
- RabbitMQ topology hidden in application logic instead of explicit owned configuration.

### Critical: Config-Server / Env Migration Drift

- mixed access patterns for the same property;
- env/config names that disagree across application, config-server, and deployment manifests;
- config getters that can throw where an apparent `||` fallback cannot run;
- one environment configured while the release scope requires others.

### Important: Insufficient Tests

Use the repository/CI coverage threshold when present. Otherwise use 60% as the Sky baseline for
branches, functions, lines, and statements. Never lower a stricter threshold. Missing tests for
business-critical behavior, error paths, mappings, contracts, or changed values are findings even
when aggregate coverage passes.

### Important: Tests Not Using `@suites/unit`

For NestJS units, flag direct class construction, broad module bootstrapping, manual mock objects,
or weakly typed mocks when the codebase standard requires `@suites/unit`, `TestBed.solitary()`, and
`Mocked<T>`. Check interactors, validations, gateways, controllers, and RabbitMQ subscribers using
the patterns in `sky-write-code-tests`.

### Important: Missing `ARCHITECTURE.md`

Flag a missing or materially stale architecture document when ownership, contracts, persistence,
or cross-repo flows cannot be understood from current durable documentation. Do not infer that a
file is current from its date alone.

### Minor/Medium: Stale Dependencies

Use read-only package metadata when available. Record current/target versions and evidence time.
Do not install, update, or run automatic audit fixes.

### Medium: Weak TypeScript Typing

Flag unjustified `any`, ignored type errors, unsafe assertions, missing return types at contracts,
and DTO/domain leakage across Clean Architecture layers. Treat search matches as candidates until
the surrounding code confirms the risk.

## Phase 3 - Prioritize

For every finding score:

- `impact`: 1 low to 5 high;
- `risk`: 1 low to 5 high;
- `effort`: 1 easy to 5 hard;
- `priority = (impact + risk) * (6 - effort)`.

Record severity, file:line evidence, confidence, cross-repo dependency, and the smallest useful
remediation. Treat a production hardcode or a repository with no tests as high-severity debt.
RabbitMQ declarations count as valid infrastructure-as-code only when ownership is explicit.

## Output

Read `references/tech-debt-output-contract.md` completely and use it as the only report format.
Preserve its exact heading order, summary counts, prioritized table, feature-work/sprint split,
recommendation, confirmed evidence, inference, and missing evidence.

## Rules

- Never invent line evidence, coverage, dependency versions, or runtime impact.
- Do not mix GitLab vulnerability ledger state into this code audit.
- Use `sky-trace-rabbitmq` or `sky-plan-change` before proposing cross-service refactors.
- Recommend `sky-take-ticket`, `sky-document-repository-architecture`, or
  `sky-write-code-tests` only when the ranked finding actually calls for that owner.
