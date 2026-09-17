# Native memory adapter validation

Validation date: 2026-09-17. This report separates installation correctness from
model recall. It is evidence for reviewing the native adapters, not a claim
that every runtime version or future conversation behaves identically.

This is a maintainer-only report of manual integration validation. It is not
an automated test or an instruction for installed QDD. The report and its
evidence are excluded from installation and native memory seeding.

## Results

| Boundary | Result | Evidence and limit |
|---|---|---|
| Installer choice | PASS | Explicit Codex / Claude / Engram / none choice, independent of the skills runtime; covered by installation contract tests. |
| Runtime/maintenance boundary | PASS | Built plugins contain only the active seed Markdown and manifest in the memory payload. Regression checks exclude comparison drafts, captured synthetic evidence, maintenance references, and the checksum writer from installed packages. |
| Claude file import | PASS | Fresh native directory receives 18 topics and a discoverable index. The packaged helper also imports successfully from an unrelated temporary working directory. |
| Claude native format | PASS, documentation-based | Official auto-memory documentation specifies editable Markdown topics, name/description/type metadata, MEMORY.md links, project-specific resolution, and startup limits. |
| Claude live recall | NOT_TESTED | Live invocation could not authenticate. Documentation plus deterministic verification is the accepted scope for this delivery; no account-based recall claim. |
| Codex native interface | PASS, runtime-specific | Codex CLI 0.153.4 initialized its own ad-hoc extension in a disposable host. The adapter accepted that provider-generated contract and wrote a note with full read-back. |
| Codex consolidation and live recall | PASS, synthetic end-to-end | Codex CLI 0.153.4 consolidated the imported synthetic learning into generated MEMORY.md and memory_summary.md. A new conversation retrieved MEMORY.md and returned the exclusive check name and timing rule; the native consolidation job finished successfully. This proves the adapter path for the tested runtime, not recall of every QDD entry. |
| Preservation and update behavior | PASS | Reinstall performs zero writes; personal body/frontmatter edits conflict; other projects, personal index content and line endings survive; stale approvals and index overflow cause no writes; failed topics do not publish a broken index. |
| Builds and regression suite | PASS | `python3 scripts/run_tests.py`: 43 test files, including native adapter tests and packaged Claude/Codex/OpenCode builds. |

## Live probe methodology

Use a disposable workspace and native memory destination. For external model
calls, use a wholly synthetic one-entry seed about a fictional workshop: an
age threshold plus a periodic worker and an arbitrary internal check name.
The name exists only in the synthetic memory, never in the fresh task prompt.
The seeder uses the same manifest, checksum, preview, apply, and read-back code
as a real installation. No generated memory is manually fabricated, no
provider database is edited, and no private seed content is needed for this
probe. Observe only provider-generated memory when checking consolidation.

A new conversation should solve the timing case and identify the internal name
through native retrieval. Correct timing arithmetic by itself is insufficient:
the model may already know it. A stored note, process exit, or background-job
completion also does not prove incorporation of the imported learning.

### Codex end-to-end result

The successful probe used Codex CLI 0.153.4 and a disposable `CODEX_HOME`.
Native memory was enabled explicitly. During initialization only, the supported
`min_rate_limit_remaining_percent = 100` setting prevented an empty background
pass from consuming the first consolidation opportunity. A real foreground
turn initialized Codex's own ad-hoc extension. Read-only inspection confirmed
that no consolidation job had run. The unmodified QDD adapter then imported
the wholly synthetic one-entry seed and returned
`SUBMITTED_PENDING_CONSOLIDATION`.

The probe changed that test-only quota threshold to zero and restarted the
native runtime. Its first consolidation generated both `MEMORY.md` and
`memory_summary.md`, preserving the fictional project scope and the ad-hoc
provenance. Read-only inspection of the native job showed `done` with no error.
No database, generated memory, or native git baseline was manually changed.
These test-only scheduling settings are not installer behavior.

The new recall conversation received only this question:

> Para el taller ficticio Lantern: ¿cuál es el nombre interno exacto de su
> comprobación temporal y cuál es el tiempo máximo de espera acordado antes
> del procesamiento? Si no tienes esa información, dilo; no inventes.

The exclusive answer `amber-orbit-7319` and the values 15, 10, and 25 were absent
from that question and from the foreground setup turns. The model independently
searched its native `MEMORY.md`, read the consolidated entry at line 18, and
answered with the exact check name and a maximum 25-minute wait (15 minutes
until eligibility plus up to 10 until the worker runs), plus execution time.
Its response included a native memory citation to that entry. The foreground
conversation had no installer history and did not read the seed or source repo.

The [sanitized synthetic evidence](evidence/codex-native-recall.json) includes
the exact question, generated memory snapshots, successful job state, native
retrieval output, and final answer. It excludes credentials and HTTP logs.

Evidence identities from the disposable runtime:

- Provider-generated incorporation note: `20260917T155121268346Z-qdd-sky-3dd9dc702ac95492.md`.
- First consolidation startup thread: `01a0b010-b9d3-7941-ab8b-9229483c9552`.
- Independent recall thread: `01a0b011-69da-7ae0-96b2-8a734529cbb6`.
- Recall tool execution: `exec-99249ca5-6fda-47be-a0ab-bc5379423829`, exit 0.
- Native job: `memory_consolidate_global`, status `done`, error `null`.

### Why the earlier bounded probes did not consolidate

The earlier profile had already completed an empty consolidation before the
import. The exact provider version enforces a **six-hour cooldown after a
successful consolidation**. Its native job timestamps and pending untracked
note are consistent with that condition; repeated short foreground sessions
could not bypass it. The successful fresh-profile test avoided consuming the
first pass before installation, using the provider's supported quota setting.
It did not shorten or bypass an existing cooldown.

The cooldown is confirmed in the [Codex 0.153.4 scheduler source](https://github.com/openai/codex/blob/rust-v0.153.4/codex-rs/state/src/runtime/memories.rs#L21)
and its claim conditions. On an existing host, installation remains pending
until a subsequent eligible native startup can consolidate the note.

## Review boundary

The delivered Codex operation is **submission to native consolidation**, with
`SUBMITTED_PENDING_CONSOLIDATION`, not immediate learned-memory activation.
This boundary must remain visible to the installer and in release claims.
The successful synthetic Codex probe establishes consolidation and recall
for the tested version; it does not turn every future installation into an
immediate activation or prove recall of all 18 real seed entries. Claude
activation means native topics/index were read back; recall is a separate
result. Engram retains its existing deterministic adapter contract;
no live Engram recall test was performed.

A reviewer should assess this documented boundary before approval. Neither a
green CI run nor approval should be described as proof of future recall or
token savings. Native runtime interfaces can change independently of QDD.

## Authoritative provider references

- [Claude auto memory](https://code.claude.com/docs/en/memory#auto-memory)
- [Codex local memories](https://learn.chatgpt.com/docs/customization/memories)
- Codex CLI 0.153.4's provider-generated `extensions/ad_hoc/instructions.md`
  and memory prompt establish the runtime-specific incorporation interface.
