---
name: sky-rebuild-tag-chain
description: 'Rebuild an explicitly ordered chain of existing Sky release tags over a corrected base while preserving semantic scope and auditable backups. Use when retagging, an earlier hotfix, or broken ancestry requires a chain rebuild. Do not use for one new tag, a normal release branch, or ambiguous source history.'
---

# Rebuild Tag Chain

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

This is an advanced capability installed only by explicit selection. No core
workflow may activate it.

## Owner

Own chain topology, historical functional sources, per-tag semantic manifests,
strict ancestry, backup coverage, and the final rebuilt branch. The single-tag
object/message contract remains owned by `sky-manage-release-tag`.

## Procedure

1. Resolve the corrected base, ordered target tags, historical source ref for
   each target, changelog strategy, branch, and expected MR behavior.
2. Before touching refs, state the final topology only when more than one
   material interpretation exists; otherwise continue automatically.
3. Refresh remote object/peeled refs. A divergent local tag is not authoritative.
4. Build a falsifiable per-tag manifest:
   required behavior/paths/signatures, allowed delta, and explicit exclusions.
5. Create and verify backup refs before replacing any target.
6. Rebuild functional commits and metadata commits in order. Use the single-tag
   contract for each target; do not duplicate or relax it.
7. Prove semantic inclusion/exclusion, metadata-only release commits, strict
   first-parent ancestry, required builds/tests, and final branch shape.
8. Before remote publication, enumerate backup tags, force-pushed tags, branch,
   and MR. One explicit approval may cover exactly that batch, never merge/Jira.
9. Re-read remote refs after publication and report the chain.

A skipped, failed, or inconclusive semantic/build/ancestry gate blocks
publication and `release-ready`.
