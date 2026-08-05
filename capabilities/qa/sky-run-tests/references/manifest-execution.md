# Verified test-plan input

Accept either an unsplit `test_plan*.md` or the `manifest.md` created by
`sky-plan-tests`. Resolve the input before setup or execution:

```text
python3 scripts/resolve_test_plan.py <path-to-test-plan-or-manifest>
```

The command emits JSON with:

- `input_type`: `plan` or `manifest`;
- `source`: the authoritative complete plan;
- `source_sha256`: the verified source digest;
- `total_tcs`: the authoritative case count;
- `execution_files`: the only files to execute, in order.

For a manifest, resolution fails unless all of these are true:

1. `Source` is a relative existing file inside the plan workspace and its
   SHA-256 matches.
2. Part filenames are consecutive from `part-001.md`.
3. Every part exists and its SHA-256 matches.
4. Every declared first/last TC and count matches the part.
5. TC IDs are globally contiguous from `TC-01`, with no duplicate or missing
   case across parts.
6. The concatenated part cases match the authoritative source plan exactly.

Do not continue on resolver failure. Do not edit hashes, reorder rows, execute
an unlisted part, or treat the repeated part preamble as another setup round.
Read shared metadata and compile the shared setup from `Environment Profile`,
`Test Data Setup`, `External Dependencies`, and `Agent Capabilities` in
`source` once;
traverse `execution_files` only for ordered case execution.
