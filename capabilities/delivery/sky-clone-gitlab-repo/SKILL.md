---
name: sky-clone-gitlab-repo
description: 'Clone one already-resolved Sky GitLab repository into an explicit workspace destination. Use when the user or an authorized workflow needs the missing checkout; do not perform ambiguous discovery, create a branch, or modify the remote project.'
---

# Clone GitLab Repo

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Procedure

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
