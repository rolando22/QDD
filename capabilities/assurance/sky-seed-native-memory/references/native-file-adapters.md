# Native file memory adapters

## Installation choice and identity

Ask **Where should QDD import its initial experience: Codex, Claude, Engram,
or none?** Reuse an explicit answer in the installation request. Show every
option even if unavailable, with its readiness and missing prerequisite.
Choosing a provider does not authorize an undisclosed path. Include the exact
root, project, active IDs, and proposed content in the installation preview.
The user can choose a destination different from the agent running installation.
Do not automatically enable memory, change configuration, or install a provider.

- **Codex:** resolve the selected host's effective `CODEX_HOME` from that
  runtime/configuration (default `~/.codex`); the destination is its `memories/`
  directory. Verify memories are enabled and the runtime exposes the ad-hoc
  notes contract before apply. On a new machine, initialize that Codex host's
  memory feature first, with the user's setup choice, then rerun plan.
- **Claude:** resolve the project's actual auto-memory directory from `/memory`
  or the runtime-provided location, accounting for `CLAUDE_CONFIG_DIR`, custom
  `autoMemoryDirectory`, and the repository/worktree identity. Do not guess the
  encoded directory name from a checkout path. Verify auto memory is enabled.
  A confirmed root may be empty on first installation.
- **Engram:** use the shared MCP contract and its confirmed project.
- **none:** return `SKIPPED`; installing skills and packaged seed still proceeds.

For file providers, `--project` is the selected workspace's canonical identity,
usually its absolute repository root. Keep it identical across updates. It is
included in every imported record and in destination filenames. The helper
requires an explicit destination; it never guesses paths or reads credentials.
Unsupported interfaces return `NOT_ACTIVATED_UNSUPPORTED`. A disabled memory
feature is a setup prerequisite, not proof of native activation.

## Plan and apply

From the installed skill directory:

```text
python3 scripts/native_memory.py plan --provider <codex|claude> \
  --destination <confirmed-native-memory-root> --project <confirmed-project>
```

The helper resolves the packaged source/manifest as `seed_memory.py` does.
`--memory-dir` can specify the source pair explicitly. Show `provider`,
`destination`, `project`, `seed_version`, `counts`, each record state, and the
exact `writes`. After approval for that plan:

```text
python3 scripts/native_memory.py apply --provider <codex|claude> \
  --destination <same-root> --project <same-project> --approve-plan <plan_id>
```

Apply recomputes the plan and rejects changed content or destination state.
Every written file is read back in full. Topic failures do not stop independent
writes; Claude's index is published only after referenced writes succeed.
Unrelated files, existing index text, personal edits, retired records, and
other projects are preserved. Modified managed content is `CONFLICT`.
A changed learning requires a greater seed version; an old installation cannot
silently downgrade it. Reapplying an identical seed performs zero writes.
Never delete native memories as part of installing or updating QDD.

## Claude auto memory

The adapter adds one Markdown topic per active learning, with Claude's native
`name`, `description`, and `type: feedback` frontmatter and QDD provenance.
Files are named `qdd-sky-<project-digest>-<stable-id>.md`. `MEMORY.md` gets a
link for each available topic. Existing index text is preserved byte-for-byte;
missing QDD links can be repaired without rewriting topic content.

If the resulting index exceeds 200 lines or 25,000 UTF-8 bytes, return
`BLOCKED` with zero writes. Compacting personal memory is a separate operation.
`ACTIVATED` proves files and index read-back; `recall: NOT_TESTED` remains until
an independent fresh conversation actually retrieves and applies a learning.

## Codex native incorporation

The verified local interface is Codex CLI 0.153.4's native ad-hoc extension.
It accepts additions through `memories/extensions/ad_hoc/notes/` and consolidates
them into generated memory. This is a runtime-specific interface, not a public
stable import API. The installed runtime's instructions must still match; the
helper checks for `extensions/ad_hoc/instructions.md` before writing and never
creates that provider-owned contract itself.

One approved import creates one timestamped `qdd-sky-<project-digest>.md` note
containing the active stable IDs and their learnings. Updates append a new note;
previous incorporation notes and generated files are never edited. Notes state
the applicable project and imported provenance, and request preservation of
personal corrections. Codex's memory store is host-wide: that project boundary
is contextual, not an enforced per-project store.

Return `SUBMITTED_PENDING_CONSOLIDATION` after successful note read-back.
A repeated identical note returns `UNCHANGED` with `consolidation: PENDING`;
it proves deduplication, not consolidation. Do not write `MEMORY.md`,
`memory_summary.md`, raw rollouts, or private databases to accelerate it.
Consolidation is scheduled by Codex and may be delayed by idleness or quota.
Codex CLI 0.153.4 also enforces a six-hour cooldown after a successful
consolidation, including an empty initial pass. Importing a note during that
interval does not bypass it; another eligible native startup is needed after
the cooldown. This is provider behavior, not an installer delay setting.
Creating a note alone does not prove that a new consolidation was scheduled.
Do not promise first-conversation recall: keep the submission pending until
native generated memory and a fresh-session check provide evidence.

## Acceptance evidence

Record storage/import, consolidation, and recall separately. Deterministic
file tests prove structure, idempotence, conflict preservation, and read-back.
They do not prove model behavior. For live acceptance, use a disposable native
profile with permission for that runtime's model execution:

1. Select a provider during installation and import the approved seed.
2. For Codex, wait for normal native consolidation; verify the scoped learning
   exists in generated memory without changing generated files.
3. Open a fresh conversation, without installer history or QDD source context.
4. Present a realistic case, such as an age threshold plus scheduler cadence.
   Do not ask the agent to read QDD. Verify native retrieval and an answer that
   includes both the threshold and cadence, with evidence of the recalled entry.
5. Reinstall and check zero duplicate writes; test a personal correction and
   a newer seed without overwriting the correction.

If live execution is unavailable, report `recall: NOT_TESTED`; do not claim
that prompt assembly, a file checksum, or a mock proves learned behavior.

## Provider evidence

- [Claude auto memory](https://code.claude.com/docs/en/memory#auto-memory):
  native topic files, editable index, scope resolution and startup limits.
- [Codex memories](https://learn.chatgpt.com/docs/customization/memories):
  local generated state and asynchronous consolidation.
- [Codex 0.153.4 consolidation scheduler](https://github.com/openai/codex/blob/rust-v0.153.4/codex-rs/state/src/runtime/memories.rs#L21):
  six-hour success cooldown and claim conditions.
- Runtime verification: Codex CLI 0.153.4 exposes the ad-hoc notes instructions
  in its memory prompt and its provider-generated extension contract. Recheck
  the selected installation's interface; do not assume this version's
  extension exists in every Codex distribution.
