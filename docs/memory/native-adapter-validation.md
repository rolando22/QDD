# Native memory adapter validation

Validation date: 2026-09-17. This report separates installation correctness from
model recall. It is evidence for reviewing the native adapters, not a claim
that every runtime version or future conversation behaves identically.

## Results

| Boundary | Result | Evidence and limit |
|---|---|---|
| Installer choice | PASS | Explicit Codex / Claude / Engram / none choice, independent of the skills runtime; covered by installation contract tests. |
| Claude file import | PASS | Fresh native directory receives 18 topics and a discoverable index. The packaged helper also imports successfully from an unrelated temporary working directory. |
| Claude native format | PASS, documentation-based | Official auto-memory documentation specifies editable Markdown topics, name/description/type metadata, MEMORY.md links, project-specific resolution, and startup limits. |
| Claude live recall | NOT_TESTED | Live invocation could not authenticate. Documentation plus deterministic verification is the accepted scope for this delivery; no account-based recall claim. |
| Codex native interface | PASS, runtime-specific | Codex CLI 0.153.4 initialized its own ad-hoc extension in a disposable host. The adapter accepted that provider-generated contract and wrote a note with full read-back. |
| Codex consolidation and live recall | NOT_CONFIRMED | A synthetic import was submitted to a real isolated runtime. Its bounded background test did not produce the synthetic learning in generated MEMORY.md. No positive fresh-session recall result is claimed. |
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

The Codex test used an isolated host, enabled native memory, normal configured
models, and read-only foreground sessions. Its test-only idle threshold was
zero to allow a bounded observation window; this is not an installation
setting. One early short-lived process reported a background consolidation
failure. A persistent runtime completed an empty consolidation, but did not
establish incorporation of the subsequent synthetic seed during the probe.
The underlying scheduling cause remains unconfirmed.

## Review boundary

The delivered Codex operation is **submission to native consolidation**, with
`SUBMITTED_PENDING_CONSOLIDATION`, not immediate learned-memory activation.
This boundary must remain visible to the installer and in release claims.
Claude activation means native topics/index were read back; recall is a
separate result. Engram retains its existing deterministic adapter contract;
no live Engram recall test was performed.

A reviewer should assess this documented boundary before approval. Neither a
green CI run nor approval should be described as proof of future recall or
token savings. Native runtime interfaces can change independently of QDD.

## Authoritative provider references

- [Claude auto memory](https://code.claude.com/docs/en/memory#auto-memory)
- [Codex local memories](https://learn.chatgpt.com/docs/customization/memories)
- Codex CLI 0.153.4's provider-generated `extensions/ad_hoc/instructions.md`
  and memory prompt establish the runtime-specific incorporation interface.
