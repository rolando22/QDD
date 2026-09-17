# Native memory seed contract

## Seed sources

Resolve the first complete pair:

1. source tree: `../../../docs/memory/qdd-sky.md` and
   `../../../docs/memory/qdd-sky.seed.json`;
2. flat runtime: `../_qdd-docs/memory/qdd-sky.md` and
   `../_qdd-docs/memory/qdd-sky.seed.json`.

From the skill directory, validate the pair before provider access:

```text
python3 scripts/seed_memory.py --memory-dir <resolved-memory-dir> check
```

The active Markdown sections are the content source. The manifest owns stable
IDs, status, type, tags, seed version, project scope, topic prefix, and SHA-256
checksums. `qdd-sky-beta.md` is comparison material and must never be seeded.

## Provider boundary

Runtime and memory provider are separate choices. Claude, Codex, OpenCode, or
another agent may use Engram, another provider, or no persistent provider.
Offer Codex, Claude, Engram, and none during installation, and use the user's
explicit choice. Choosing none returns `SKIPPED` with zero writes. Discover
available interfaces to report readiness, never to make the choice implicitly.
The skills runtime directory and the native memory destination are separate.

Codex and Claude use the native file adapters documented in
`native-file-adapters.md`. Their actual roots must be resolved before approval;
Codex's host-wide memory uses contextual project scope, not storage isolation.
Do not claim project-isolated storage for Codex.

The Engram adapter is Gentleman Programming Engram with these structured
MCP operations and fields:

- `mem_current_project` returns an unambiguous current project and source;
- `mem_search` accepts query, project/scope where supported, and returns IDs;
- `mem_get_observation` returns an envelope whose `result` text contains the
  full content followed by `Session:`, `Project:`, `Scope:`, and `Topic:` lines;
- `mem_save` accepts title, content, type, project, scope, `topic_key`, and
  `capture_prompt=false`.

If any required operation or field is absent, schema-incompatible, or belongs
to a different product also named Engram, return `NOT_ACTIVATED_UNSUPPORTED`.
Do not write. Do not install a provider. Do not copy the seed into `AGENTS.md`,
`CLAUDE.md`, `.sky-ai/memory`, or another instruction/context file. Do not add
a QDD retriever as fallback.

OpenCode instructions, AgentMemory, and other stores require their own
verified adapters. Until one exists here, their state remains untouched.
Never fall back from a selected provider to another destination.
The ban on context files does not exclude Claude's actual auto-memory index
or Codex's native incorporation notes; neither is a QDD startup injector.

## Native file plan

For Codex or Claude, follow `native-file-adapters.md` and use the bundled
`native_memory.py plan|apply`. Plan is read-only. It binds the selected root,
project, seed, existing content, and exact proposed writes to `plan_id`.
Reuse the installation approval for that exact plan; a changed plan needs
review of the changed scope. The token is a stale-plan check, not a substitute
for user approval or filesystem permissions.

## Engram plan

1. Call `mem_current_project`. Reject ambiguity and invented project names.
   Keep its exact project and project source for every write and result.
2. List seed IDs without rendering all bodies:

   ```text
   python3 scripts/seed_memory.py --memory-dir <resolved-memory-dir> list
   ```

3. For each manifest ID, search the current project and `scope=project` for
   the exact `qdd-sky/<id>` topic. Retrieve full candidate observations. Ignore
   unrelated topics and personal/global scope. When an explicit read reports
   an unknown project but `mem_current_project` resolved that same project from
   current repository or config context, treat it as an empty first install;
   do not generalize that exception to ambiguity or a different project.
4. For every candidate, extract only the textual `result` from the
   `mem_get_observation` envelope into a private temporary file. Normalize the
   documented Engram text shape; do not assume observation fields exist at the
   envelope root:

   ```text
   python3 scripts/seed_memory.py --memory-dir <resolved-memory-dir> \
     normalize-engram --input-file <engram-result-text>
   ```

   Fail closed if the header or `Project` / `Scope` / `Topic` metadata is
   missing. Aggregate only those normalized objects into a private JSON array,
   then classify it:

   ```text
   python3 scripts/seed_memory.py --memory-dir <resolved-memory-dir> plan \
     --existing-file <temporary-json> --project <confirmed-project>
   ```

5. Interpret states exactly:

   - `ADD`: no project-scoped record uses that topic key.
   - `UPDATE`: one intact QDD-managed record carries an older checksum.
   - `UNCHANGED`: one intact record matches the current checksum.
   - `CONFLICT`: duplicates, mismatched seed ID, or content changed without a
     matching checksum. Preserve it and require a separate resolution.
   - `RETIRED_NOT_PRESENT`: do nothing.
   - `RETIRED_PRESERVED`: do not update or delete the existing record.

Delete the temporary comparison file after the plan is complete. It must never
become a project artifact or contain unrelated provider memory.

## Approval and apply

Show all `ADD`, `UPDATE`, and `CONFLICT` IDs before writes. A QDD installation
approval covers memory writes only when the preview named the provider,
project, exact records, and plan states. Otherwise ask once for that exact
memory plan. `plan` never needs write approval.

For each approved `ADD` or `UPDATE`, render only that record:

```text
python3 scripts/seed_memory.py --memory-dir <resolved-memory-dir> render --id <id>
```

Call `mem_save` with the rendered `title`, `content`, `type`, `scope=project`,
confirmed `project`, stable `topic_key`, and `capture_prompt=false`. Reusing the
topic key is the update mechanism. Never send the beta, retired entries,
unrelated memories, or raw provider exports.

After every save, search the exact topic again, call `mem_get_observation`,
normalize its `result`, and run the normalized observation through `plan`
again. Require `UNCHANGED`: this recalculates SHA-256 from the full returned
payload instead of trusting the embedded checksum marker. A tool success or a
matching marker without this full-content read-back is not activation proof.

Continue other independent IDs after an isolated failure. Finish `PARTIAL`
with exact failed IDs and evidence. Never retry a known incompatible schema,
switch provider, create a fallback store, or overwrite a `CONFLICT`.

## Update and retirement rules

Second execution over the same seed must produce only `UNCHANGED` plus retired
states and perform zero writes. A later seed version adds missing IDs and
updates only intact `qdd-sky/*` records whose checksum changed. It never
rewrites personal/global memory or non-QDD topics.

Retirement is non-destructive. A retired ID stays in the manifest so upgrades
do not recreate it, but an existing provider record remains until the user
approves an exact delete in a separate operation.
