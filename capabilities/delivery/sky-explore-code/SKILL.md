---
name: sky-explore-code
description: 'Explore Sky code read-only to locate components, explain architecture, compare implementations, or trace a bounded flow. Use for "where is this implemented?" or "how does this work?"; do not create persistent docs, perform a full contract audit, or modify code.'
---

# Explore Code

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Procedure

1. Resolve the explicit repo or search the current workspace by identifiers.
2. Read local instructions and inspect entrypoints, symbols, configuration, and
   tests using targeted searches.
3. Trace only as far as needed to answer the question. If a complete multi-hop
   compatibility proof is required, stop with a bounded handoff recommending
   `sky-trace-contract`; do not invoke it from this capability.
4. For Vue/single-spa/SystemJS work, load
   [references/microfrontends.md](references/microfrontends.md).
5. Cite repository-relative paths and symbols; distinguish direct evidence from
   inference.

Stop after the explanation. Do not edit code, write `ARCHITECTURE.md`, create a
plan, or activate a workflow.
