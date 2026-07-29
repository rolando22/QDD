---
name: sky-plan-tests
description: 'Create a focused test strategy or durable test plan for a known change. Use when the user asks for test cases, QA scenarios, a test plan, or what must be verified. Do not execute tests, create fixtures, assess captured evidence, or publish results.'
---

# Plan Tests

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Contract

Plan only. Do not run commands, call environments, create a PNR, capture evidence, or publish.

## Inputs

- change/ticket and acceptance criteria;
- affected repositories and boundaries;
- intended environment;
- known candidate version when planning post-deploy verification;
- risk surfaces: internal logic, HTTP, RabbitMQ, persistence, UI, multi-repo, provider.

Mark assumptions and unresolved inputs. Do not invent endpoints, credentials, fixtures, URLs, or
deployed versions.

## Strategy

Choose the smallest sufficient coverage:

- local logic: focused unit/component tests;
- UI: local browser smoke for rendering/interaction, plus the deployed
  functional route only when the claim concerns QA/Stage behavior;
- HTTP: producer serialization and consumer acceptance; add boundary E2E only
  when both candidate artifacts are available;
- RabbitMQ: publisher payload, exchange/routing/binding, queue/consumer,
  ACK/NACK or DLQ, persistence, and observable side effect;
- persistence: compatibility and migration behavior, cleanup of test state,
  and the externally observable read or side effect;
- local→QA: the local candidate drives the client while every QA dependency and
  evidence boundary is named explicitly; never call this a QA deployment;
- multi-repo: verify deployed identity for every participating artifact before
  remote behavior;
- config/deploy: prove deployment/configuration before behavior;
- Stage: minimal smoke on the same already promoted artifact.

Escalate from focused or contract checks to E2E only when a changed boundary,
unavailable substitute, or promotion claim requires it. Do not add browser,
runtime, persistence, or full-path coverage merely because those strategies
exist.

Prefer one to three promotion-critical happy paths. Add alternative/error cases only when the change
modifies them.

## Environment Rules

- Local: deterministic fixtures and local services are allowed.
- QA: use isolated fixtures and declare shared-state mutations.
- Stage: conservative smoke; no chaos or unapproved seeding.
- Prod: plan read-only monitoring only, never functional mutation.

Use `templates/test-plan.md` only when explicitly requested or required for multi-repo work,
contract risk, or a real cross-person/session handoff. Otherwise return the strategy in active
context without creating an intermediate Markdown file.

When composed by an automatic workflow, return readiness internally and end without asking whether
to continue. A direct invocation ends after the plan.

## Output

For every case include ID, environment, preconditions, safety class, steps, expected result,
observable side effect, evidence to capture, and automation/manual status.
