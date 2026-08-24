---
name: sky-create-mr
description: 'Use when a user explicitly asks to create or reuse a Sky GitLab MR/PR, or when an authorized workflow reaches its MR stage. Not for merge, Jira writes, release publication, or deploy.'
disable-model-invocation: false
allowed-tools: Bash(glab *), Bash(git *), Bash(jq *)
---

# Create Merge Request

Create or reuse one real GitLab MR for an exact source/target pair. The request
authorizes the normal push required for that source branch, but never merge,
approval, Jira writes, tag publication, release, or deploy.

Use this capability only for repositories governed by the Sky GitLab delivery
flow. A workflow/library repository with a repository-declared direct
publication rule stays outside this capability.

## Description contract

Read [references/mr-description-contract.md](references/mr-description-contract.md)
before preparing the summary or invoking any backend. Pass only the concise
final business/code outcome. The headings, emoji, order, blank lines, and Jira
link label remain exact.

`scripts/render-description.sh` is the shared renderer and guard for `glab` and
GitLab MCP paths. Never hand-build an alternative body.

## Direct invocation

Resolve the repository, current source branch, repository-declared target,
title, concise summary, ticket when present, and readiness evidence. Default to
`main` only when the repository declares no different target. Direct invocation
requires a clean worktree so visible uncommitted work is not mistaken for MR
content.

Invoke `scripts/create-mr.sh` without `--prepared-sha`.

## Workflow invocation

Consume the repository, target, title, summary, ticket/Jira Release context,
squash/cleanup policy, and prepared commit SHA already produced by the workflow.
Do not reread code, reconstruct the ticket, or repeat review/build/test evidence.

- `sky-take-ticket` and ordinary `sky-prepare-release`: use the default normal
  push policy and pass `--prepared-sha <sha>`.
- `sky-rebuild-tag-chain`: the publication batch already owns the branch push;
  pass `--prepared-sha <sha>` and `--push-policy verify-only`.

`--prepared-sha` must equal current `HEAD`. It allows unrelated preserved
worktree changes because the workflow already owns commit scope; it never allows
a different commit to be published.

## Deterministic operation

Use:

```bash
scripts/create-mr.sh --target <branch> --title <text> \
  --description-file <summary-path> [--ticket PROJECT-123] \
  [--prepared-sha <sha>] [--push-policy ensure|verify-only] \
  [--squash] [--keep-source-branch]
```

When a ticket is present, load `SKY_JIRA_BROWSE_BASE_URL` from runtime
configuration or `<workspace>/.sky-ai/qdd.env`.

The executor owns these invariants:

1. Capture current `HEAD` as the expected source SHA.
2. Query the exact source/target pair in all states. Reuse one open MR. When no
   open MR exists, closed or merged history requires a new material decision.
3. With `ensure`, push exact HEAD to the same-named branch on the resolved
   remote. A successful explicit push is sufficient; do not add tracking-ref or
   `ls-remote` equality ceremony. With `verify-only`, compare the existing remote
   source ref to expected HEAD without pushing. Recover idempotently if another
   creator wins the create race.
4. Set Draft=false, squash and source cleanup explicitly. Squash defaults to
   false and remains false for release/tag-chain ancestry.
5. Read the MR back and verify source, target, opened state, source SHA, exact
   title/body, Draft=false, squash, and cleanup. Success is the normalized JSON
   emitted by `scripts/verify-readback.sh`; creation output alone is not proof.

If `glab` is unavailable but GitLab MCP is available, use the same rendered body
and exact-pair/state rules, then pipe the complete MCP read-back JSON through
`scripts/verify-readback.sh`. Use one backend for lookup, mutation, and read-back.

Return the normalized MR result and carry supplied Jira Release metadata
separately. Do not merge, approve, alter Jira, create tags, or deploy.
