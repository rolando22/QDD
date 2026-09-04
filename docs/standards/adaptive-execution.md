# Adaptive execution and blocker discipline

QDD recipes, tool orders, and named integrations are proven defaults, not closed
allowlists. When the preferred path is unavailable or fails, continue through
other available in-scope tools, authenticated sessions, connectors, APIs, CLIs,
repository-native mechanisms, and read-only evidence sources that can produce
the same outcome without changing its meaning.

Before returning `BLOCKED`:

1. identify why the preferred path failed;
2. inspect the current runtime for equivalent built-in or already configured
   alternatives;
3. try the safe alternatives covered by the original request;
4. when an alternative needs new authority or materially changes scope, propose
   it with its trade-off instead of treating the preferred recipe as mandatory;
5. return `BLOCKED` only when an indispensable prerequisite remains after those
   alternatives, and list the paths attempted or ruled out with evidence.

A missing named tool, one failed command, or one unavailable integration is not
by itself a blocker when an equivalent route exists. Do not bypass an explicit
environment, mutation, publication, or irreversible-action authority gate.

## Proactive maintenance feedback

When a user-provided alternative, correction, or improvement succeeds or
reveals a reusable gap in QDD, finish the requested outcome and then recommend
a durable QDD update. Name the observed gap, the proven alternative, the owning
surface, and the focused regression validation that should preserve it.

Route the recommendation to the narrowest owner: a shared standard or
`AGENTS.md` for cross-cutting policy, the owning workflow or capability for a
repeatable operation, and the owning capability plus packaged agent contract
for review behavior. The recommendation is advisory and must not block the
current result. Do not mutate QDD without an explicit request, and do not turn
an unproven hypothesis or one-off workaround into a global rule.
