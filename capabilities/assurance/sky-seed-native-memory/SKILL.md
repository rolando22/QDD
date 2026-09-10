---
name: sky-seed-native-memory
description: 'Import or update the curated QDD Sky seed in an already configured native persistent-memory provider during QDD installation or upgrade. Use only for an explicit memory-seeding request or as an approved installation step. Do not invoke from delivery, QA, investigation, or release workflows.'
---

# Seed Native Memory

## Goal

Add QDD learnings once to the developer's existing project-scoped memory and
let that provider own retrieval afterward. Never create a parallel QDD memory
store or add a recurring workflow lookup.

## Reference Loading

Read `references/native-memory-seed-contract.md` completely before planning or
writing. It defines provider support, checksums, conflict handling, approval,
read-back, and terminal states.

## Invocation

- Argument hint: `plan|apply [--provider engram]`

## Procedure

1. Resolve the packaged `qdd-sky.md` and `qdd-sky.seed.json` from the paths in
   the reference. Run the bundled validator before inspecting provider state.
2. Detect the persistent-memory provider independently from the active agent.
   The current adapter supports Engram only when all required Engram MCP tools
   and their expected fields are available.
3. Build and show the complete `ADD / UPDATE / UNCHANGED / CONFLICT / RETIRED`
   plan without writing. If no verified adapter exists, return
   `NOT_ACTIVATED_UNSUPPORTED` with zero writes and no fallback.
4. For `apply`, reuse an exact installation approval that already included the
   memory plan; otherwise request approval once. Upsert only approved
   `qdd-sky/<stable-id>` records.
5. Read every changed record back from the provider and verify project, scope,
   topic key, seed ID, and checksum. Continue independent records after an
   isolated failure and report the failed IDs.

## Result

Return provider, project, seed version, counts by plan state, changed IDs,
conflicts, read-back failures, and one terminal state:

- `ACTIVATED`
- `UPDATED`
- `UNCHANGED`
- `PARTIAL`
- `NOT_ACTIVATED_UNSUPPORTED`
- `BLOCKED`

Do not claim that installation alone proves future recall quality or token
savings. The configured provider controls indexing and retrieval.
