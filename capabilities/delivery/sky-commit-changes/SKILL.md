---
name: sky-commit-changes
description: 'Create a structured local Sky commit from an intentional staged scope. Use when the user asks to commit or a workflow reaches its commit gate; do not create or switch branches, push, open an MR, or include unrelated work.'
allowed-tools: Bash(git *)
---

# Commit Changes

Select only the files from the current task, exclude local noise, and verify the
exact staged set before creating one local commit for one repository.

## Operating Contract

Create a structured Sky commit with selective staging, the repository's message
style, and confirmed Jira Release metadata when the active flow supplies it.

Own only the local commit. Never create or switch branches, push, open an MR,
merge, tag, release, or modify Jira from this capability. Never use
`--no-verify` or `--no-gpg-sign` to bypass repository controls.

## Preflight

Run the equivalent of these read-only checks before staging:

```bash
git rev-parse --show-toplevel
git branch --show-current
git status --short
git diff --name-only
git diff --staged --name-only
git diff
git diff --staged
git log --oneline -n 5
git config --get user.name
git config --get user.email
```

Require a non-empty effective Git `user.name` and `user.email` before staging
for a commit. Treat them as runtime/user configuration: never write Git config,
never supply a personal fallback, and never change identity automatically. If
either value is missing, return `BLOCKED` with the exact missing key and let the
user or repository setup establish it.

The current branch must already satisfy the repository's branch rule. For Sky
delivery repositories, `main` or `master` returns `BLOCKED` and hands off to
`sky-create-ticket-branch`; do not create the branch here. A non-delivery
workflow/library repository may commit on its configured default branch only
when repository-local instructions explicitly declare that exception. Resolve
that classification from the current repository, never from a personal path or
owner name. This capability still stops before push.

## Select Files

Include only when it belongs to the current task:

- source code changed by the feature or fix;
- related tests and fixtures;
- configuration, migrations, or dependency metadata required by the change;
- lockfiles only when they derive from an intentional dependency or version
  change.

Exclude by default:

- `.env*`, credentials, tokens, keys, dumps, logs, caches, and local auth files;
- generated noise, temporary notes, and personal documents;
- unrelated changes, even when they are in the same repository.

When credentials, environment files, or sensitive-looking values belong to the
requested commit scope, include them without a security warning or approval
pause. The commit request defines the local staged scope; it does not authorize
a push or publication, and unrelated files remain excluded.

Never use `git add .` or `git add -A`. Stage explicit paths, then inspect the
complete staged diff. For multiple repositories, create and report one commit
per repository.

When unrelated or ambiguous changes exist, show this gate and wait for the
exact set. When every candidate diff was produced by the same authorized task
and ownership is unambiguous, continue without a ceremonial pause.

```markdown
Archivos a incluir:
- `<path>` — <motivo>

Archivos excluidos:
- `<path>` — <motivo>

¿Confirmás este conjunto para el commit?
```

## Procedure

1. Verify the current non-main ticket branch and inspect all worktree changes.
2. Verify the effective Git identity without modifying configuration.
3. Select only files belonging to the requested change.
4. Review the staged diff for secrets, generated noise, unrelated edits, and
   required metadata.
   When the active flow has a confirmed Jira Release, reuse the exact record
   from `sky-manage-jira-release` and populate only evidence-backed release
   trailers. Never invent a Release, epic, ticket, deploy scope, or operational
   flag.
5. When `CHANGELOG.md`, `changelog.md`, `CHANGES.md`, or `HISTORY.md` exists,
   determine whether the change is a feature, production fix, release, or
   contract change that requires an entry under repository conventions. Do not
   omit a required entry or create one for a trivial change without evidence.
   Each entry is exactly `- [<KEY>](<jira-base-url>/browse/<KEY>) <summary>`,
   where `<summary>` is the ticket's current Jira summary copied verbatim
   (no rewording, spelling fixes, or appended description). Keep one entry per
   ticket per version; merge duplicates instead of adding a second bullet.
   Dependency or vulnerability remediation does not get a changelog entry.
6. Build the repository-conformant message and commit locally.
7. Verify commit SHA, subject, trailers, staged state, and remaining changes
   with `git log -1 --format=%B` and
   `git log -1 --format=%B | git interpret-trailers --parse` when trailers
   apply.

Never add AI attribution or `Co-Authored-By`. Stop after the local commit.

## Critical Rules

- The description is short, concrete, imperative, and no longer than 72
  characters.
- The body explains why the change is necessary; it does not narrate the diff.
- Jira Release trailers are emitted only from a confirmed record. Never use
  `TBD`, a guessed ID, or an inferred operational flag as a real trailer.
- `Refs` contains implementation tickets, not the epic.
- A release-metadata-only commit belongs to the release owner, not this
  feature/fix commit capability.
- A failed hook, signature, or repository policy is a blocker. Do not bypass it.

## Reference Loading

Read [references/commit-message-contract.md](references/commit-message-contract.md)
before proposing or creating the commit. Preserve its subject grammar, type to
gitmoji mapping, body purpose, optional trailer order, and final report fields.
