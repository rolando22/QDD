---
name: sky-create-mr
description: 'Create a real Sky GitLab merge request from a ready source branch. Use when the user asks for an MR/PR or a workflow promises MR_READY; the request authorizes only the prerequisite source-branch push, never merge, Jira, release, or deploy.'
disable-model-invocation: false
allowed-tools: Bash(glab *), Bash(git *)
---

# Create Merge Request

## Invocation Metadata

- Argument hint: `[target-branch] [--title <text>] [--description-file <path>]`
- Without a target, resolve the repository-declared default MR target; use
  `main` only when no different target is declared.
- Ask only for a missing title or concise final-change description. In
  non-interactive mode, pass both `--title` and `--description-file`.

```text
sky-create-mr
sky-create-mr develop
sky-create-mr develop --title "PROJECT-123 <final outcome>" --description-file <path>
```

## Operating Contract

Create or reuse one GitLab MR for the exact source/target pair, with a compact
final-change description and source-branch cleanup enabled. The user request to
create the MR authorizes the prerequisite push of that exact source branch, but
never authorizes merge, approval, Jira writes, release, or deploy.

Use this only for a repository whose current remote and local instructions
declare the Sky GitLab delivery flow. A workflow/library repository explicitly
configured for reviewed direct publication to its default branch is outside
this MR capability; resolve that exception from repository-local policy rather
than a personal absolute path.

## Preflight

Run or obtain the equivalent evidence before MR creation:

```bash
git branch --show-current
git status --short
git log --oneline <target>..HEAD
git log -1 --format=%B
git log -1 --format=%B | git interpret-trailers --parse
git config --get user.name
git config --get user.email
```

The effective Git identity is evidence only. Never set `user.name` or
`user.email`, copy a personal identity into configuration, or use an identity
flag to bypass repository policy. A missing identity blocks any prerequisite
commit/amend; it does not authorize automatic configuration.

Resolve:

- source branch and same-named remote tracking ref;
- target branch, using `main` only when the repository declares no other
  target;
- ticket from explicit context, branch, changelog, or commits;
- confirmed Jira Release metadata when the parent flow already has it;
- whether the branch is a normal feature/fix or a release/tag-chain branch.

Normalize a ticket only for its title and link (`PROJECT-123`); preserve the
actual lowercase source branch. If no ticket exists for an explicitly
authorized release MR, use a neutral release title and omit the Jira-link
section instead of fabricating a ticket.

## Procedure

1. Confirm repository, source branch, target, ticket or release scope, commits, and
   final validation certificate. Default the target to `main` only when the
   repository does not declare another target. Normalize a known ticket to
   uppercase in the MR title/link while preserving the actual source branch.
2. Require a clean worktree so the MR cannot omit visible local changes. Use
   `sky-push-branch` if the exact source SHA is not remote. Before creating the
   MR, require the source branch to track `refs/heads/<same-source-name>` and
   local `HEAD`, the tracking ref, and a fresh `git ls-remote --heads` result
   for that configured remote ref to match.
3. Build a concise business/code description. Exclude agent process, commands,
   validation chatter, tag mechanics, and internal handoff notes. Render it
   exactly with the headings and link label from the MR description contract.
4. Query the exact source/target pair through GitLab MCP before creating. If an
   open MR already exists, read it back and return that MR instead of creating a
   duplicate. If the exact pair has only a closed or merged MR, report that
   state and require a material decision before creating another.
5. Use the same GitLab MCP for exact MR creation and read-back. When that
   capability is unavailable, record the limitation and use `glab`. Create a
   normal MR, not Draft, with source branch cleanup enabled. Keep squash
   disabled by default. Release/tag-chain MRs must keep squash disabled because
   ancestry is part of their contract. Enable squash only when a confirmed Jira
   Release flow or repository rule explicitly requires it; report a conflict
   before creation.
6. Read back title, source/target, URL, state, commits, and pipeline availability.

After the source branch is synchronized, the deterministic fallback is
`scripts/create-mr.sh` with explicit title, description file, and target branch.
Its direct form is:

```bash
scripts/create-mr.sh --target <branch> --title <text> \
  --description-file <path> [--ticket PROJECT-123] [--squash]
```

When a ticket link is included, load `SKY_JIRA_BROWSE_BASE_URL` from runtime
configuration or `<workspace>/.sky-ai/qdd.env`. Ticket keys match `PROJECT-123`.

Do not merge, approve, alter Jira, create tags, or deploy.

## Squash and Source Branch Rules

- Enable source-branch deletion by default. Disable it only when the user or a
  confirmed repository release rule requires preserving the branch.
- Keep squash disabled by default.
- Release, rebuild, tag, retag, and tag-chain branches always keep squash
  disabled because their ancestry is part of the release contract.
- Enable squash only when a confirmed Jira Release flow or repository rule
  requires it and the final squash commit preserves required trailers.
- When the selected tool cannot set either checkbox reliably, create/read back
  the MR and report the exact manual checkbox action; do not claim it was set.

## Output

Return this deterministic operation result after reading the MR back:

```markdown
MR:
- url: <url>
- source: <branch>
- target: <branch>
- state: <opened | existing-open>
- squash: enabled | disabled | manual-check-required
- delete_source_branch: enabled | disabled | manual-check-required

Jira Release:
- release_name: <name | no aplica | pendiente>
- release_id: <id | no aplica | pendiente>
- release_url: <url | no aplica | pendiente>
- promotable: sí | no | no aplica

Validación remota:
- source SHA: <sha>
- tracking ref: <ref>
- MR read-back: OK

Siguiente operación recomendada:
- `sky-review-code-change` si el MR todavía necesita revisión.
```

If unresolved Jira Release metadata is required for later promotion, keep the
MR business-focused and report `promotable: no`; never invent metadata to fill
the result.

## Reference Loading

Read [references/mr-description-contract.md](references/mr-description-contract.md)
before preparing the description or invoking any MR creation path. The same
contract applies to GitLab MCP, `glab`, and `scripts/create-mr.sh`; do not
rename, translate, reorder, or add sections.
