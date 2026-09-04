# QA findings fix state contract

## State location

Store state under the target workspace at:

```text
.sky-ai/artifacts/qa-fix-state/<ticket-or-source-slug>.json
```

The path is workspace-relative. Never persist a personal absolute path. Write
through a temporary sibling and atomically replace the state file.

## Source identity

Compute `summary_md5` from the exact source summary bytes before parsing. Use an
available system MD5 command or standard-library implementation without
rewriting the source. Persist source references relative to the workspace.

Required top-level fields:

```json
{
  "schema_version": 1,
  "source_path": "relative/path/to/summary.md",
  "summary_md5": "32 lowercase hexadecimal characters",
  "iteration": 1,
  "ticket": "resolved ticket or null",
  "selected_ids": [],
  "dry_run": false,
  "findings": [],
  "repositories": [],
  "mutations": {"files": [], "commits": [], "pushes": []},
  "retests": [],
  "terminal_state": null,
  "updated_at": "RFC3339 timestamp"
}
```

Each finding records stable ID, source cases, classification, repository
identity, branch, status, supporting evidence, validations, and re-test state.
Repository state records repository identity, branch, observed HEAD, dirty-state
decision, and latest validation result. The standard resumability state omits
credentials, tokens, raw environment dumps, and machine-specific paths. If the
user explicitly requests an exact sensitive value in an exact local target,
warn once and honor that scoped persistence outside the standard state schema;
do not infer commit, push, or publication authority.

## Flag behavior

- `--iteracion N`: select the exact iteration; block when it contradicts the
  source identity.
- `--solo ID,...`: work only those IDs. Unknown or duplicate IDs block before
  mutation. Unselected records remain unchanged.
- `--dry-run`: prohibit file edits, worktrees, branches, commits, pushes,
  remote comments, and re-test mutations. Persist only discovery/classification
  state when the user authorized local artifact creation; otherwise return the
  preview without writing state.
- `--resume`: require existing state. Re-read the source and current repository
  identities before continuing.
- `--close`: render the handoff from reconciled evidence. Pending, blocked, or
  unexecuted work keeps its real state.

## Resume reconciliation

1. If `summary_md5` matches, retain completed records, then re-verify current
   branch, HEAD, commit existence, push read-back, validations, and candidate
   identity before relying on them.
2. If `summary_md5` changed, parse the new source and merge only records whose
   stable finding ID, source cases, repository identity, and demonstrated defect
   still match. Reopen any materially changed finding.
3. Block on removed/renamed findings with mutations, repository identity drift,
   branch contradictions, or conflicting completion evidence. Show the exact
   conflict; never silently discard work.
4. A recorded commit, push, test, or terminal state is historical evidence only.
   Current read-back is required for a current claim.

The workflow may delete state only when the user explicitly requests cleanup.
