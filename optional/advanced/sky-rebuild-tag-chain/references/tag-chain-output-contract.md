# Tag-chain output contract

These outputs are for the user or a release handoff only. Never paste previews,
refs, hashes, source snapshots, validation mechanics, or this final report into
an MR description.

## Expected-final-state preview

Use before local mutation only when the requested outcome has more than one
material interpretation:

```text
Interpretación:
- Tipo: <rebuild history | promote/rename release tag to major | metadata-only retag>
- Repos: <repo list>
- Source tag(s): <old tag(s) whose functional content is the source>
- New tag(s): <new major/minor/patch tag(s)>
- Changelog: <copy/move source sections into new version | add one deploy bullet | keep old sections | remove old sections>
- Categories: <preserve categories | force moved items under Added | other>
- Exceptions: <tickets to exclude, tickets to add, duplicate cleanup>
- Semantic scope by tag: <required behavior, observable checks, explicit exclusions>
- Version files: <package/lock metadata | authorized dependency change>
- Branch: <branch name>
- Post-tag merge: <merge --no-ff target | no merge>
- MR expectation: <create after publication and merge without squash | no MR>
```

Do not rename or omit a line. Replace empty optional values with `ninguna`.

## Publication-batch preview

After every semantic, build/test, metadata, and ancestry gate passes, preview
the exact remote batch:

```text
Original refs recorded:
- vX.Y.Z -> object <old tag-object> / peeled <source commit>

Tags to force-push:
- vX.Y.Z -> <peeled commit>
- vY.Z.W -> <peeled commit>

Branch to push:
- <rebuilt-branch> -> origin/<rebuilt-branch>

Required MR behavior:
- create after remote-ref verification | no MR
- merge without squash | not applicable
- target: <target branch | not applicable>

Semantic scope:
- <tag>: inclusions/exclusions PASS

Mandatory validation gates:
- <tag>: <runtime> / <peeled release commit> / <commands>: PASS
```

The approval question must name this exact batch. It authorizes only the listed
force-updated release tags, branch publication, and MR creation when listed. It
never authorizes MR merge, Jira, Confluence, deploy, rollback, or an unlisted
ref.

## Final report

Always close the completed or blocked flow with:

```markdown
Base hotfix:
- <base-tag> -> <peeled commit>

Refs originales:
- <old target tag> -> object <old tag-object> / peeled <source commit>

Nueva cadena:
- <base-tag> -> <feature commit target 1> -> <bump/tag target 1> -> <feature commit target 2> -> <bump/tag target 2> -> <merge commit>

Refs remotas:
- <target-tag-1> -> object <hash> / peeled <commit>
- <target-tag-2> -> object <hash> / peeled <commit>

Validación:
- ancestry checks: OK | BLOCKED
- semantic scope: <per-tag results>
- mandatory validation gates: <tag / runtime / peeled commit / commands: PASS | BLOCKED>

MR:
- <url | not created | not requested>
- Importante: merge sin squash | no aplica
```

Use `not published` under `Refs remotas` when publication was not approved or a
gate blocked it. Keep `BLOCKED` on the exact failed/inconclusive line; never
convert an unavailable required validation into `OK`.
