## Handoff triggers

If `sky-reconstruct-ticket-branch`, `sky-build-release-branches`, or
`sky-prepare-release` detects any of these patterns, hand off here before
creating a normal feature/release branch:

- "recrear tags", "rearmar tags", "retag", "rebuild tags"
- "hotfix en un tag anterior"
- "el tag history no incluye vX.Y.Z"
- "recrear tags existentes conservando su SHA fuente"
- "vA.B.C -> vX.Y.Z -> vY.Z.W -> merge --no-ff"
- "tengo que recrear varios tags"

Do not continue as a standard feature-branch flow unless the user confirms they only need one new clean branch/tag and no existing tag must be moved.

Use `/sky-manage-release-tag` for every tag created or recreated inside this flow.
This skill owns the chain/ancestry; `sky-manage-release-tag` owns tag-message and
peeled-commit correctness.

---

## Clarification gate

Auto-detect what you can from the current repo and conversation, then ask only for missing critical data.

### Outcome gate: stop before touching refs

Before creating/editing commits, tags, changelog, or remote refs, write a compact expected-final-state summary and ask for confirmation whenever there is more than one plausible interpretation.

This is mandatory for requests that say or imply:

- "mismo contenido del tag actual pero con bump mayor"
- "renombrar el tag a una version mayor"
- "tomar lo de vA.B.C y dejarlo como vX.Y.Z"
- "tag actual de RPP", "tag post RPP", "rollback tag", or "tag mayor"
- any multi-repo retag where the changelog meaning is not explicitly defined

Do not infer silently whether the user wants a metadata-only bump or a semantic rename of the release. These produce different changelog and MR outcomes.

Expected-final-state summary template:

```text
Interpretacion:
- Tipo: <rebuild history | promote/rename release tag to major | metadata-only retag>
- Repos: <repo list>
- Source tag(s): <old tag(s) whose functional content is the source>
- New tag(s): <new major/minor/patch tag(s)>
- Changelog: <copy/move source sections into new version | add one deploy bullet | keep old sections | remove old sections>
- Categories: <preserve categories | force all moved items under Added | other>
- Exceptions: <tickets to exclude, tickets to add from Unreleased, duplicate cleanup>
- Semantic scope by tag: <for each tag: required ticket/delta, paths or content signatures, changelog entries, and explicit exclusions with a falsifiable check>
- Version files: <package.json/package-lock only | dependencies change>
- Commit strategy: <one combined commit per rebuilt existing tag (default, including allowlisted corrections folded into that tag) | explicit split requested by user>
- Branch: <branch name>
- Post-tag merge: <merge --no-ff origin/main | no merge>
- MR expectation: <create after publication and merge without squash | no MR>
```

If the user has already provided every item, continue. If any line is unknown and affects the final changelog, tag ancestry, or remote refs, ask before proceeding. Prefer one short confirmation question over implementing the wrong history.

### Semantic scope gate

When the request names a ticket, feature, route, asset, changelog entry, or
explicit exclusion, prepare a compact semantic manifest before changing refs.
The manifest is per target tag because a later tag inherits earlier content and
can add a different delta.

```text
vX.Y.Z (previous tag: vA.B.C)
- must include: <ticket/change>; evidence: <source commits inspected>; check: <paths, content signatures, and/or changelog entry>
- must exclude: <ticket/change>; check: <path/signature/changelog entry that must be absent>
```

For wording such as "all changes of VC-XXXX", inspect the candidate commits and
their paths first; do not let one principal commit stand in for the ticket.
Record the inspected commits as source evidence, but do not require them to be
ancestors of the rebuilt tag: this workflow can replay their deltas onto a new
base. A check must instead prove the resulting files/content or changelog state.

Every exclusion needs a falsifiable check. If a ticket has no unique path,
signature, or changelog entry that can be checked, ask the user to define the
observable exclusion before creating commits or tags. Do not copy `Unreleased`
from `main` into a release section until its entries have been checked against
the manifest.

For tag-chain rebuilds, default `MR expectation` to `create after publication and merge without squash`. Use `no MR` only when the user says so explicitly. The final publication approval must name MR creation as part of its scope, so that approval authorizes the MR after the remote refs are verified and does not require a second confirmation.

Required inputs:

| Input | Meaning | How to infer |
|---|---|---|
| `repo_path` | Repo where tags will be rebuilt | current git repo, repo name in request, or GitLab URL |
| `base_tag` | Corrected hotfix/base tag that all later tags must contain | explicit tag like `v2.9.6` |
| `target_tags` | Ordered tags to recreate after the base | explicit list like `v3.0.1 v3.1.1` |
| `source_refs` | Old refs whose content/deltas must be reapplied | recorded remote peeled SHA for each current target tag before replacement |
| `functional_source_ref` | Exact historical tree that defines the target tag’s code scope | normally the recorded old target peeled SHA; never infer `origin/main` from “fuente actual” |
| `branch_name` | Working branch/MR branch | `fix/<ticket>-rebuild-tags` or `fix/rebuild-tag-chain-YYYYMMDD` |
| `changelog_strategy` | Whether to move/copy source changelog sections, preserve categories, force `Added`, remove old sections, or add a single deploy bullet | explicit user wording; otherwise ask |
| `exceptions` | Tickets/entries to add, remove, deduplicate, or keep in `Unreleased` | explicit user wording; otherwise ask if the source changelog has duplicates or unrelated entries |
| `semantic_scope` | Per-target inclusions and exclusions with evidence that can be tested on the rebuilt tag | mandatory when the request names ticket/change scope, paths, assets, changelog entries, or exclusions |
| `commit_strategy` | One combined release commit per rebuilt tag or an explicitly requested functional/release split | default to one commit per rebuilt existing tag; a correction authored during the rebuild does not imply a split |

### Commit-strategy gate

Default to `one commit per tag` when every target tag already exists, its
original peeled commit was recorded, and every functional difference from that
source is protected by the semantic manifest. This includes a correction
authored during the rebuild when that correction intentionally belongs to the
existing tag.

Do not select two commits merely to make a newly authored correction visible.
The recorded source, semantic manifest, and explicit source-drift allowlist own
that provenance. Use a split functional/release shape only when the user asks
for it. If a change belongs after the existing tag, stop and confirm whether it
is a normal new release or hotfix instead of forcing it into this rebuild.

Example: removing bindings introduced incorrectly in `v4.0.0` and rebuilding
that tag plus later tags means one combined commit for each rebuilt tag.

Ask at most these questions, only when needed:

1. `Cual es el tag base corregido que debe quedar en la historia?`
2. `Cuales tags hay que recrear, en orden?`
3. `Para cada tag, la fuente exacta es el remoto publicado o que ref/SHA local debo usar?`
4. `El changelog del nuevo tag debe mover las entradas reales del tag fuente, o solo agregar una nota de deploy/version bump?`
5. `Para cada tag, que cambios/rutas/entradas deben estar y que ticket o evidencia debe quedar fuera?`

If target tags already changed and no recorded original source SHA exists, stop.
You cannot reconstruct the intended old delta safely from the tag name alone.

### Source-selection guard

Before any code is copied, write this line for every rebuilt target:

```text
vX.Y.Z functional source: <recorded-old-peeled-sha> (not origin/main)
```

The SHA on this line must be the literal `source_ref` returned for the source
the user selected. A local tag may populate it only when it was selected by a
full ref or SHA and snapshotted without drift.

`origin/main` is not a functional source for an existing release tag unless the
manifest names an exact commit/delta from it. It is allowed only after every tag
has passed its semantic checks, as the second parent of the final `merge --no-ff`.

If the user says “usar el fuente actual”, resolve the ambiguity explicitly;
never default silently to local or remote:

- for an existing release tag, ask whether “actual” means the published remote
  peeled SHA or an exact local rebuild ref/SHA;
- for a named new ticket, it means only the inspected ticket delta;
- it never means “copy all current main code”.

For a request to keep a target tag’s code unchanged while splitting another
release, add a mandatory equality rule:

```text
must preserve: all functional paths from <old-target>
allowed functional delta: <explicit paths/signatures only, or none>
```

The requested changelog change does not authorize any functional path change.

If the user corrects the interpretation mid-flow, stop and re-run this outcome gate from the corrected wording before making more commits or pushing refs.

---
