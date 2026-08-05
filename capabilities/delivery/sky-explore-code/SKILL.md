---
name: sky-explore-code
description: 'Explore Sky code read-only to locate components, explain architecture, compare implementations, or trace a bounded flow. Use for "where is this implemented?" or "how does this work?"; do not create persistent docs, perform a full contract audit, or modify code.'
---

# Explore Code

Explore the codebase with concrete `file:line` evidence, bounded call chains,
runtime/configuration surfaces, certainty labels, and the next operation only
when the evidence reveals one.

## Operating Contract

Explore Sky code without modifying it. Locate components, explain flows, map
dependencies, compare implementations, find patterns, and answer codebase
questions with concrete file/function evidence.

## Reference Loading

1. Read
   [references/exploration-output-contract.md](references/exploration-output-contract.md)
   before formatting every answer.
2. For Vue/single-spa/SystemJS work, also read
   [references/microfrontends.md](references/microfrontends.md).

Select exactly one primary structure from the output contract: `Where`, `How`,
or `Dependencies`. Do not merge their headings into an improvised generic
report.

## Workflow Summary

1. Resolve the explicit repo or search the current workspace by identifiers.
2. Consult `sky-consult-knowledge-source` before broad navigation. Reuse a
   current, complete document for orientation, but verify changed or
   contract-critical claims against the current checkout.
3. Read local instructions and inspect entrypoints, symbols, configuration, and
   tests using targeted searches.
4. Trace only as far as needed to answer the question. If a complete multi-hop
   compatibility proof is required, stop with a bounded handoff recommending
   `sky-trace-contract`; do not invoke it from this capability.
5. For Vue/single-spa/SystemJS work, load
   [references/microfrontends.md](references/microfrontends.md).
6. Cite repository-relative paths and symbols; distinguish direct evidence from
   inference.

Stop after the explanation. Do not edit code, write `ARCHITECTURE.md`, create a
plan, or activate a workflow.

When the requested repository is not available locally, use
`sky-find-gitlab-repo` first and `sky-clone-gitlab-repo` only after one exact
project and destination are resolved. Do not treat an unavailable checkout as
proof that the repository or behavior does not exist.
