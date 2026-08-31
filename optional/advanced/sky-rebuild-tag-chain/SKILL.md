---
name: sky-rebuild-tag-chain
description: 'Rebuild an explicitly ordered chain of existing Sky release tags over a corrected base while preserving semantic scope and auditable object/peeled source snapshots. Use when retagging, an earlier hotfix, or broken ancestry requires a chain rebuild. Do not use for one new tag, a normal release branch, or ambiguous source history.'
---

# Rebuild Tag Chain

This is an advanced capability installed only by explicit selection. No core
workflow may activate it.

## Owner

Own chain topology, historical functional sources, per-tag semantic manifests,
strict ancestry, previous-ref snapshot coverage, and the final rebuilt branch.
The single-tag object/message contract remains owned by
`sky-manage-release-tag`.

## Reference Loading

1. Read `references/handoff-and-clarification.md` before touching commits,
   tags, branches, changelog, or refs.
2. Read `references/snapshot-and-rebuild.md` before snapshots, rebuild branches,
   semantic manifests, protected-file checks, or target-tag reconstruction.
3. Read `references/merge-verify-push-output.md` before merging the target
   branch, verifying first-parent history, publishing refs, validating remote
   peeled commits, or creating the MR.
4. Read `references/tag-chain-output-contract.md` before any user preview or
   terminal report. Preserve its exact expected-final-state, publication-batch,
   and final-report shapes. These are user/handoff outputs and never MR content.

Use `scripts/verify-tag-chain.sh` for local and remote peeled-commit ancestry
and strict history-shape verification. The script complements, but never
replaces, the semantic manifest and required build/test gates.

Use the dependency-owned
`../sky-manage-release-tag/scripts/snapshot_remote_tag.py` once for every base
and target tag before reconstruction. In the source distribution, resolve the
same helper from `capabilities/release/sky-manage-release-tag/scripts/`.

## Procedure

1. Resolve the corrected base, ordered target tags, and exact functional source
   for each target from the user's intent. A source must be the published remote
   tag or a full local ref/commit SHA; do not choose by tag name or timestamp.
   Also resolve changelog strategy, branch, and expected MR behavior.
2. Before touching refs, emit the exact expected-final-state preview when more
   than one material interpretation exists; otherwise continue automatically.
3. Snapshot every base and target through `snapshot_remote_tag.py`, passing the
   already selected `--source-remote` or `--source-ref`. Use its literal
   `source_ref`; the remote snapshot is the comparison baseline and never
   overwrites a local candidate. If the selected source excludes remote
   history, require exact confirmation before changing a target.
4. Build a falsifiable per-tag manifest:
   required behavior/paths/signatures, allowed delta, and explicit exclusions.
5. Rebuild one combined release commit per existing target tag by default. Fold
   the preserved historical delta, every explicitly allowlisted correction that
   belongs to that tag, and its release metadata into that commit. Use a split
   functional/metadata shape only when the user explicitly requests it.
6. Prove semantic inclusion/exclusion, the selected commit strategy, strict
   first-parent ancestry, exact tag messages, required builds/tests, and final
   branch shape with the restored verification procedure and script.
7. Before remote publication, emit the exact publication-batch preview with
   recorded original refs, force-pushed tags, branch, MR behavior, semantic
   scope, and mandatory gates. One explicit approval may cover exactly that
   batch, never merge/Jira.
8. Re-read remote refs after publication. When the approved publication batch
   includes MR creation, call `sky-create-mr` with the final rebuilt branch
   `HEAD` as `--prepared-sha` and `--push-policy verify-only`: this capability
   already owns the branch push, so MR creation verifies instead of repeating
   it. Then return the exact compact report.

A skipped, failed, or inconclusive semantic/build/ancestry gate blocks
publication and `release-ready`.
