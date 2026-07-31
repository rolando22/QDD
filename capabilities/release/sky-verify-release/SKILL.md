---
name: sky-verify-release
description: 'Perform an independent read-only verification of a Sky release candidate, branch, tag, or published refs. Use when proving manifest scope, ancestry, metadata, remote peeled tags, MR, and pipeline state. Do not use to create, repair, push, retag, merge, deploy, or publish documentation.'
---

# Verify Release

## Owner

Own independent release truth. This capability never repairs what it finds and
never reuses stale remembered refs as current evidence.

## Reference Loading

Read `references/release-verification-report.md` completely before starting the
verification. Collect evidence against its fixed sections and return the exact
`Confirmado`, `Contradicho`, `Evidencia faltante`, and terminal-verdict
structure without collapsing unknown evidence into success or failure.

## Procedure

1. Identify repository, candidate branch/commit/tag, declared base, tickets,
   intended environment, and manifest.
2. Use the bundled read-only verifier for deterministic local ancestry,
   annotated-tag, metadata-only, and optional fresh remote tag checks:

   ```bash
   python3 scripts/verify_release_refs.py \
     --repo <repo-root> \
     --require-annotated <vX.Y.Z> \
     --metadata-only <release-ref> \
     --remote origin \
     <base-ref> <release-ref> <candidate-ref>
   ```

   The helper never fetches, checks out, creates, or updates refs. A caller that
   needs refreshed tracking branches must obtain that read-only evidence
   separately and within authority.
3. Refresh remote branch and object/peeled tag refs.
   Ref identity alone does not prove content: when the current remote object is unavailable locally,
   inspect it through an authenticated compare/file API or an isolated temporary fetch/checkout,
   and report the evidence source and timestamp without altering the user's worktree.
4. Prove the candidate includes every declared functional change and excludes
   every named unrelated behavior. Ancestry or changelog alone is insufficient.
5. Verify release metadata, lockfile consistency, metadata-only release commit,
   annotated tag message, and peeled commit.
6. Verify branch topology and squash policy for the release type.
7. Use GitLab MCP to read the current MR and relevant pipeline/jobs. Record a
   missing MCP capability before using authenticated GitLab API/CLI.
   Distinguish a tag pipeline blocked only by pre-merge ancestry from functional
   validation.
8. For tag publication/rewrite or a high-risk multi-repo release, send the
   complete fresh verification bundle to the packaged
   `release_evidence_auditor`. The bundle must include repository, refs,
   manifest, semantic inclusion/exclusion evidence, metadata, MR/pipeline
   evidence, source and timestamp. The auditor challenges this bundle and never
   replaces current remote verification.
9. Return the exact verification report from the reference with terminal
   verdict `RELEASE_READY`, `NOT_READY`, or `BLOCKED`.

If agent support is unavailable, apply the same assurance criteria inline.
Absence of the agent blocks only an explicitly requested independent review.
Keep the audit in active context unless a real handoff requires persistence.

No check may mutate refs, rerun pipelines, update GitLab, or write Jira.
