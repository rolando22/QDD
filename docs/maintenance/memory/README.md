# Memory adapter maintenance

This directory is for maintaining QDD, not for using installed QDD. Nothing
here is packaged into plugins, copied by the installer, injected as native
memory, or referenced by runtime capabilities and workflows.

- [Validation report](native-adapter-validation.md): results of manual native
  integration checks, provider versions, and their limits.
- [Captured synthetic evidence](evidence/codex-native-recall.json): a static
  transcript and generated snapshots from one manual Codex probe. It is not
  an executable test or input consumed by the automated test suite.
- [Expanded seed proposal](qdd-sky-beta.md): inactive wording for maintainer
  comparison; never an installation source.

The installable seed consists only of `docs/memory/qdd-sky.md` and
`docs/memory/qdd-sky.seed.json`. Automated regression tests live in `tests/`;
`tests/test_plugin_build.py` checks the actual plugin payload excludes this
maintenance material and any synthetic recall data.

## Updating the active seed

After reviewing a changed learning and its seed version, refresh checksums
from the source checkout with `python3 scripts/maintain_memory_seed.py`.
Then run `python3 tests/test_native_memory_seed.py`. The checksum writer is
maintainer tooling and is not included in the installed seeder CLI.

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
