---
name: sky-prepare-release
description: 'Prepare a verified change for release by validating release inputs, version artifacts, repository consistency, and handoff readiness. Use when the user asks to prepare a release after verification. Do not use to run QA, diagnose incidents, deploy an environment, or claim a deployment succeeded.'
---

# Prepare Release

## Goal

Create a `RELEASE_READY` handoff from already verified changes. This workflow consumes verification
evidence; it never owns test execution or QA publication.

## Workspace Memory

After loading strict owner contracts, invoke `sky-retrieve-memory` exactly once
with this workflow name and a 3-8 keyword query for the requested boundary. Use
only the returned entries; never open the complete QDD memory as fallback.
Combine them with runtime-provided personal memory without replacing it.
Current repository, remote, deployment, and runtime evidence takes precedence.
Missing or unmatched QDD memory does not block release preparation.

## Reference Loading

1. Read `references/classic-preparation-flow.md` completely at workflow entry
   to preserve routing, auto-detection, version confirmation, changelog,
   package/lockfile, validation, release-commit, push/tag, Jira Step, and
   multi-repository rules.
2. Read `references/release-topology.md` completely before branch, commit, tag,
   or merge work. Apply it independently in every repository.
3. Read `references/release-handoff.md` before reporting. Preserve its field
   names, order, terminal values, and separate QA execution/evidence/Jira
   states.

Each composed capability must load and render its own contracted output; this
workflow carries those artifacts forward without reformatting them.

Also load the adaptive-execution standard from the first path that exists:
`../../docs/standards/adaptive-execution.md` in the source tree or
`../_qdd-docs/standards/adaptive-execution.md` in a flat installation. Apply it
before any terminal `BLOCKED` result without bypassing release authority gates.

## Preconditions

- Identify the release version, target repositories, included tickets, and target branch. Require an
  environment only when the requested artifact or current evidence is environment-specific.
- Require a current `sky-verify-change` handoff or equivalent direct evidence.
- Block on `FAIL`, `BLOCKED`, rejected downstream values, unresolved contract risk, or unknown
  candidate identity.
- Consume `Estado de ejecución`, `Veredicto de evidencia`, and `Estado Jira`
  separately from the QA/verification handoff. If publication was requested
  and remains pending for a promotion-required case, report the promotion
  blocker without publishing it here.

Readiness is internal. Continue automatically through authorized preparation steps and skip
inapplicable capabilities without asking whether to proceed. Persist release artifacts only when
they are the requested deliverable or a real multi-repo/contract handoff requires them.

A repository version is an input to the mutation, not a readiness prompt.
Render the exact version proposal from `classic-preparation-flow.md` and obtain
confirmation before editing release metadata. Confirm each repository version
independently.

## Execution Mode

At entry, read `.sky-ai/preferences.md` from the active workspace when it exists. If it does not
exist, use automatic mode for this run and offer the portable first-use setup without blocking
authorized preparation.

- `automatic`: continue through authorized local preparation and declared remote artifacts without
  readiness prompts.
- `manual`: pause only before the first local mutation and after consolidated validation before the
  commit or first remote write. Do not pause between capabilities and do not create a Markdown file
  for either pause.

Tag publication/rewrite and external documentation retain their explicit authority gates.

## Workflow

1. Auto-detect repository, branch, worktree state, package manager/runtime,
   current version, changelog, tags, and functional commits before asking for
   discoverable data. Reconcile the exact commits/MRs intended for the release.
   Resolve the Jira
   Release record and ticket `fixVersion` through `sky-manage-jira-release`.
   For a partial release, render and validate its exact manifest before branch
   or tag work. Missing or ambiguous Jira Release metadata sets
   `Promotable: no` and blocks release branch, tag, and final-merge operations;
   it does not invent a Release or authorize a Jira write.
2. Confirm current remote target-branch identity and content, version, changelog,
   package/lockfile consistency, and release branch rules per repository. `ls-remote` proves ref
   identity only; inspect content through a current authenticated compare/file API or an isolated
   temporary fetch/checkout, and record source plus timestamp. Do not overwrite or clean the user's
   existing worktree to obtain fresh evidence.
3. Verify positive inclusion and negative exclusion of ticket behavior; ancestry or changelog alone
   is insufficient.
4. Update only the contracted changelog/version/required lockfile metadata and
   produce a metadata-only release commit with exact ticket parity. Run
   release-specific deterministic validations only: metadata, topology, packaging, build,
   typecheck, scoped lint/format, and related non-functional checks. Consume the existing QA handoff;
   do not repeat functional smoke or acceptance scenarios through `sky-run-local-validation`.
5. Prepare the required commit, push, MR, tag, or release artifacts only when those actions are
   explicitly within the request. Apply the repository-specific sequence from
   `references/release-topology.md`; never reuse one repository's version or
   tag assumption for another repository. When an MR is required, pass the
   prepared release commit as `--prepared-sha` to `sky-create-mr` and use its
   default `ensure` push policy; do not perform a separate ordinary branch push
   or repeat release validations inside MR creation.
6. Compose the standard compact deploy Step through
   `sky-create-jira-deploy-step` when the release needs a promotion handoff.
   Produce its exact local draft after the repository/tag set is current.
   Create or update it only after approval of the exact content, destination,
   owner, confirmed Related Work ticket set, and intent. After creation, the
   capability links those tickets through idempotent Jira `Relates` links and
   verifies them by read-back. `prepare release` alone never authorizes the
   Jira writes.
   A missing portable owner/project/parent/field mapping yields
   `BLOCKED_CONFIG`.
7. Draft a full deploy document through `sky-write-deploy-doc` only when the
   user explicitly requests it or evidence shows real complexity:
   configuration, RabbitMQ, persistence/migrations, feature-flag sequencing,
   multi-repository contract order, or non-trivial rollback/operational
   prerequisites. A routine one-table Step does not justify a full document.
   Publish a final document to Confluence or link it in Jira only when the
   original request or a later approval names the exact content and
   destination. Use the owning publication capability and re-read the result.
8. Produce the release handoff in `references/release-handoff.md`.

## Boundaries

- Do not execute functional tests or create QA evidence. Never infer a
  Jira/Confluence write from “prepare release”; compose it only under the exact
  publication authority described above.
- Do not deploy QA, Stage, or Prod.
- Do not claim a tag or deployment exists without current remote/runtime evidence.
- Never push directly to protected delivery branches or force-push a branch.

## Terminal States

- `RELEASE_READY`: all declared local/remote preparation artifacts are ready for the next declared
  release action.
- `TAG_PUBLISHED`: the explicitly authorized tag was published and verified.
- `BLOCKED`: verification, contract, version, repository, or release evidence remains insufficient
  after equivalent in-scope routes were attempted or ruled out.
