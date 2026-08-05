---
name: sky-manage-jira-release
description: 'Resolve, audit, propose, or explicitly update Sky Jira Release/fixVersion metadata and partial-release manifests. Use when ticket, commit, MR, deploy documentation, release branch, or tag work depends on a Jira Release. Jira reads are allowed; creating a Release or changing fixVersion requires approval of the exact mutation.'
---

# Manage Jira Release

## Owner

Own Jira Release identity, ticket `fixVersion` association, resolution
certainty, approved Release/fixVersion mutation, and the portable partial-
release manifest. `sky-link-release-doc-in-jira` owns documentation ledgers;
release/tag capabilities own Git mutations.

## Reference Loading

1. Read `references/jira-release-contract.md` completely before resolving,
   proposing, changing, or reporting Jira Release metadata.
2. Read the first existing shared standard relative to this package:
   - source distribution:
     `../../../docs/standards/sky-delivery-destinations.md`;
   - flat installed runtime:
     `../_qdd-docs/standards/sky-delivery-destinations.md`.

The shared standard owns project `VC`, the Releases page, `fixVersion`, naming,
and resolved Release URL shape. Current Jira metadata must verify those values;
a contradiction is `BLOCKED_STANDARD_DRIFT`.
3. Before auditing commit trailers or rendering a partial-release manifest,
   use `scripts/release-unit-audit.py` and its package-relative
   `scripts/release_unit_format.py`. Do not hand-parse trailers or invent a
   second manifest renderer.

## Resolution Procedure

1. Read the exact ticket and its `fixVersion` values.
2. Read the linked Release/version metadata and parent epic when present. Read
   sibling tickets only when they can change release scope.
3. If one relevant `fixVersion` exists on the ticket, classify `green-ok`.
4. If several values exist, preserve all and resolve which belongs to the
   requested deploy; ambiguity is `red-pending`.
5. If none exists, search existing project Releases and related tickets by
   exact initiative, epic, summary keywords, repositories, and business terms.
   Parent/sibling/keyword matches are `yellow-suggestion`, never proof.
6. Prefer an existing `[VENTAS] <iniciativa>` Release. Propose a new readable
   name only when no existing Release matches; never create it implicitly.
7. Return the exact Jira Release record and alert from the reference. Missing
   metadata does not block implementation, tests, local commits, or MR drafting;
   it sets `Promotable: no` and blocks release branch/tag/final-merge operations
   that would make metadata expensive to correct.

## Mutation Modes

- `associate`: add the approved Release to one exact ticket's `fixVersion`
  without removing other values.
- `create`: create one approved Jira Release in project `VC` with the exact
  name/metadata preview.
- `audit`: read-only; never changes Jira.
- `manifest`: render the exact partial-release manifest from confirmed evidence.

For `manifest`, render the exact draft preview from the reference and confirm
it before branch/tag creation whenever any value was inferred or not already
specified by the user.

Before `associate` or `create`, preview project, ticket when applicable,
Release name/id, current values, exact change, and retained values. Execute only
after explicit approval for that mutation. Re-read Jira and return `DONE` only
when the Release or `fixVersion` is present exactly as approved.

## Boundaries

- Do not remove another `fixVersion`, release/archive/delete a Jira Release,
  transition issues, add comments, or edit descriptions from this capability.
- Do not write Confluence, Related Work, Git branches, commits, tags, or MRs.
- Never invent a Release name/id to complete a template.

## Deterministic Audit Helper

Audit commits against the confirmed Jira Release with the package-relative
helper:

```bash
python3 -B scripts/release-unit-audit.py \
  --repo <repo> \
  --range <base-tag>..origin/main \
  --jira-release "<confirmed-release-name>" \
  --jira-release-id <confirmed-release-id> \
  --base-tag-source prod \
  --base-tag-status already-in-prod \
  --format markdown
```

Use `--format manifest` for the YAML draft. The helper accepts legacy
`--release-unit` only to inspect older commits; new commits use the explicit
Jira Release trailers. Review the generated candidate before any branch, tag,
or Jira mutation.
