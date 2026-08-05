---
name: sky-reconstruct-ticket-branch
description: 'Reconstruct a clean local ticket branch from an explicit base by extracting only the declared net functional diff from mixed history. Use when the source contains unrelated commits or cherry-pick would drag context. Do not use to discard work, prepare release metadata, tag, push, merge, or open an MR.'
---

# Reconstruct Ticket Branch

## Owner

Own only ticket-delta extraction and the resulting local branch. Release
metadata, commits, tags, publication, and MR creation belong to their dedicated
capabilities.

## Operating Contract

Reconstruct one clean local ticket branch from an explicit base by applying the
ticket's accumulated net functional diff. Do not cherry-pick mixed commits: it
can carry merge context, metadata, and unrelated paths that the ticket does not
own.

## Reference Loading

Read
[references/diff-extraction-contract.md](references/diff-extraction-contract.md)
before selecting commits, classifying paths, or applying any diff. Its
inclusion/exclusion table, ambiguity gate, net-effect rule, and verification
commands are mandatory.

## Procedure

1. Require a clean worktree or create a separate clean worktree. Never stash,
   reset, discard, or carry unrelated user changes implicitly.
2. Resolve repository, ticket, clean base, destination branch, candidate commits,
   and explicit inclusions/exclusions.
3. Inspect every candidate commit and accumulated net diff. Commit messages,
   authors, or a Jira key alone do not prove ownership.
4. Create the local ticket branch from the confirmed base.
5. Apply only functional paths belonging to the ticket. Exclude changelog,
   version, lockfiles, `.env*`, credentials, generated noise, and unrelated work.
6. When commits overlap, reproduce the final intended net effect instead of
   replaying duplicate/intermediate state.
7. Prove positive inclusion and negative exclusion against the declared scope.
8. Return branch, base, applied paths, excluded paths, and unresolved runtime
   verification.

Do not preserve an incorrect initiative-introduced fallback without an explicit
business requirement. Do not publish the branch.
