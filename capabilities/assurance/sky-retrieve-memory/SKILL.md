---
name: sky-retrieve-memory
description: 'Use when a QDD workflow needs reusable operational context before broad analysis. Retrieve a bounded set of indexed QDD Sky learnings without loading the complete memory, searching personal memory, or replacing current evidence.'
---

# Retrieve QDD Memory

Return at most three relevant QDD learnings and 300 words. The packaged memory
is authoritative; workspace copies are managed mirrors.

## Procedure

1. Express the boundary as 3-8 non-sensitive Spanish or English keywords.
2. Resolve the workspace explicitly, from its Git root, or from configuration.
3. Run once:

   ```bash
   python3 scripts/retrieve_memory.py \
     --workflow <owning-workflow> \
     --query '<3-8 keywords>' \
     --workspace <workspace-root>
   ```

4. Use only the returned entries. `NO_RELEVANT_QDD_MEMORY` means continue
   without it. Treat `QDD_MEMORY_ERROR` as a non-blocking context gap. Never
   fall back to the complete memory.

## Boundaries

- Sync only QDD-managed `qdd-sky.md` and `qdd-sky.index.json`; never read or
  change sibling, beta, or runtime-native/global memory.
- Current code, configuration, remote, deployment, and runtime evidence wins.
- Use `--metrics` only for explicit benchmarking; it writes to stderr.
