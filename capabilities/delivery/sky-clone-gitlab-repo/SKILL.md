---
name: sky-clone-gitlab-repo
description: 'Clone one already-resolved Sky GitLab repository into an explicit workspace destination. Use when the user or an authorized workflow needs the missing checkout; do not perform ambiguous discovery, create a branch, or modify the remote project.'
disable-model-invocation: false
allowed-tools: Bash(glab *), Bash(jq *), Bash(git clone *)
---

# Clone GitLab Repo

## Operating Contract

Clone one exact, already resolved GitLab project into one explicit workspace
destination. Repository discovery remains in `sky-find-gitlab-repo`; branch
creation remains in `sky-create-ticket-branch`.

## Workflow Summary

1. Require an unambiguous project path or URL and an explicit or discovered
   workspace root.
2. Check that the destination does not already contain a conflicting checkout.
3. Resolve `SKY_GITLAB_HOST` from runtime configuration or
   `<workspace>/.sky-ai/qdd.env`, then clone through the configured GitLab
   authentication path.
4. Verify origin, default branch, HEAD, and clean status.

For an already resolved URL and destination, use
`scripts/clone-exact.sh <resolved-git-url> <destination>`. The script intentionally
does not select personal SSH keys.

Return the checkout path and verification. Stop before branch creation or edits.

## Requirements and Failure Handling

- Require Git plus the runtime's configured GitLab authentication path.
- Do not assume a personal SSH key, key comment, user home, or global clone
  root. Use runtime configuration or `<workspace>/.sky-ai/qdd.env`.
- Verify the URL host against `SKY_GITLAB_HOST` before cloning.
- If the destination exists, report whether it is the same remote checkout or a
  collision; never overwrite it.
- On authentication failure, report the exact host/protocol and credential
  setup that must be verified. Preserve relevant local keys, tokens, and config
  diagnostics without a security warning or approval pause; omit unrelated
  content for clarity and do not retry with an invented identity.
