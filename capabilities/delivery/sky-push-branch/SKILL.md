---
name: sky-push-branch
description: 'Push one exact Sky source branch and verify its remote SHA. Use when the user asks to publish a branch or as the declared prerequisite of MR creation; never push main/master, force a branch, create an MR, or publish tags.'
---

# Push Branch

## Operating Contract

Publish one exact current ticket branch and prove that the configured remote ref
points to the expected local SHA. Own neither commit selection nor MR creation.
Never push a protected branch, force a branch, publish a tag, or infer a remote.

## Workflow Summary

1. Verify repository, source branch, configured tracking remote, clean intent,
   and local SHA.
2. Reject `main`, `master`, ambiguous remotes, detached HEAD, and non-ticket
   branches that violate repository rules.
3. Push normally, setting upstream only when needed.
4. Verify the remote branch resolves to the expected SHA.

Use `scripts/push-current-branch.sh [remote]` after the checks above. With no
argument, the script resolves the branch's configured remote and blocks on an
absent or local-only remote.

Stop after remote verification. Never use force for branches.
