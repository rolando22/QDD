---
name: sky-seed-native-memory
description: 'Import or update the curated QDD Sky seed in a selected native persistent-memory destination during QDD installation or upgrade. Use only for an explicit memory-seeding request or as an approved installation step. Do not invoke from delivery, QA, investigation, or release workflows.'
---

# Seed Native Memory

## Goal

Add QDD learnings once to the developer's selected native memory with project
context and let that provider own retrieval afterward. Never create a parallel QDD memory
store or add a recurring workflow lookup.

## Reference Loading

Read `references/native-memory-seed-contract.md` completely before planning or
writing. It defines provider support, checksums, conflict handling, approval,
read-back, and terminal states.

## Invocation

- Argument hint: `plan|apply [--provider codex|claude|engram|none]`

## Procedure

1. Resolve the packaged `qdd-sky.md` and `qdd-sky.seed.json` from the paths in
   the reference. Run the bundled validator before inspecting provider state.
2. Ask the installer user where to import memory: **Codex**, **Claude**,
   **Engram**, or **none**. Reuse an explicit selection already provided.
   Never infer the choice from the active agent or preselect a write destination.
   Resolve and preview its actual memory root and project separately from the
   skills installation directory. `none` returns `SKIPPED` with zero writes.
   Read `references/native-file-adapters.md` for Codex or Claude; Engram uses
   the MCP procedure in the shared contract.
3. Build and show the complete `ADD / UPDATE / UNCHANGED / CONFLICT / RETIRED`
   plan without writing. If no verified adapter exists, return
   `NOT_ACTIVATED_UNSUPPORTED` with zero writes and no fallback.
4. For `apply`, reuse an exact installation approval that already included the
   memory plan; otherwise request approval once. Upsert only approved
   `qdd-sky/<stable-id>` records. For Engram, retain the approved plan and run
   `verify-engram` against freshly read observations immediately before each
   save. A changed fingerprint is a conflict even when the plan state matches.
5. Read every changed record back from the provider and verify project, native
   identity, seed ID, and checksum (including scope/topic key for Engram).
   Continue independent records after an isolated failure and report the failed IDs. Codex writes an incorporation
   note and returns `SUBMITTED_PENDING_CONSOLIDATION`; do not equate that with
   retrieval. Claude verifies its topic files and native `MEMORY.md` index.

## Result

Return provider, project, seed version, counts by plan state, changed IDs,
conflicts, read-back failures, and one terminal state:

- `SKIPPED`
- `SUBMITTED_PENDING_CONSOLIDATION`
- `ACTIVATED`
- `UPDATED`
- `UNCHANGED`
- `PARTIAL`
- `NOT_ACTIVATED_UNSUPPORTED`
- `BLOCKED`

Do not claim that installation alone proves future recall quality or token
savings. The configured provider controls indexing and retrieval.

For file adapters, report the helper's destination, plan_id, changed_paths,
readback_failures, consolidation, and recall fields too. `ACTIVATED` means
native storage and index were verified, never that future recall was tested.
