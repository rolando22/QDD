# Deterministic test-plan split contract

Split a generated plan only when either condition is true:

- it contains more than 20 `### TC-XX` cases; or
- it is larger than 120 KiB.

Run:

```text
python3 scripts/split_test_plan.py <test-plan> [--output-dir <directory>] [--max-cases 20]
```

The default output directory is `<plan-stem>_parts/`. The splitter creates:

- `manifest.md`, the only execution entry point;
- `part-001.md`, `part-002.md`, ... with at most the configured number of
  complete TCs per part.

The preamble before the first `### TC-XX` is copied into every part. A TC begins
at its `### TC-XX` heading and ends immediately before the next TC heading. The
splitter never rewrites content, renumbers IDs, or divides a TC. It refuses
duplicate IDs, missing/non-sequential IDs, plans with no TCs, plans below both
split thresholds, and an existing non-empty output directory.

An explicit output directory must be a direct child of the authoritative test
plan's directory so the manifest cannot resolve source content outside its
plan workspace.

`manifest.md` records the source plan, its SHA-256, ordered part files, first
and last TC in each part, TC count, and part SHA-256. `/sky-run-tests` must
run its `scripts/resolve_test_plan.py <manifest>` gate before setup or execution.
The gate verifies the source and part hashes, consecutive part names, declared
ranges/counts, global TC sequence, and exact part content. It returns the only
ordered `execution_files`; shared setup from the source preamble runs once for
the complete manifest, not once per part. The original plan remains
authoritative and is not deleted or modified.
