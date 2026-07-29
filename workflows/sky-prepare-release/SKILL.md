---
name: sky-prepare-release
description: 'Prepare a verified change for release by validating release inputs, version artifacts, repository consistency, and handoff readiness. Use when the user asks to prepare a release after verification. Do not use to run QA, diagnose incidents, deploy an environment, or claim a deployment succeeded.'
---

# Prepare Release

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Goal

Create a `RELEASE_READY` handoff from already verified changes. This workflow consumes verification
evidence; it never owns test execution or QA publication.

## Preconditions

- Identify the release version, target repositories, included tickets, and target branch. Require an
  environment only when the requested artifact or current evidence is environment-specific.
- Require a current `sky-verify-change` handoff or equivalent direct evidence.
- Block on `FAIL`, `BLOCKED`, rejected downstream values, unresolved contract risk, or unknown
  candidate identity.
- Keep Jira evidence status separate from execution status. If publication was requested and remains
  pending for a promotion-required case, report the promotion blocker without publishing it here.

Readiness is internal. Continue automatically through authorized preparation steps and skip
inapplicable capabilities without asking whether to proceed. Persist release artifacts only when
they are the requested deliverable or a real multi-repo/contract handoff requires them.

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

1. Reconcile the exact commits/MRs intended for the release.
2. Confirm current remote target-branch identity and content, version, changelog,
   package/lockfile consistency, and release branch rules per repository. `ls-remote` proves ref
   identity only; inspect content through a current authenticated compare/file API or an isolated
   temporary fetch/checkout, and record source plus timestamp. Do not overwrite or clean the user's
   existing worktree to obtain fresh evidence.
3. Verify positive inclusion and negative exclusion of ticket behavior; ancestry or changelog alone
   is insufficient.
4. Run release-specific deterministic validations only: metadata, topology, packaging, build,
   typecheck, scoped lint/format, and related non-functional checks. Consume the existing QA handoff;
   do not repeat functional smoke or acceptance scenarios through `sky-run-local-validation`.
5. Prepare the required commit, push, MR, tag, or release artifacts only when those actions are
   explicitly within the request.
6. Draft deploy documentation only when requested or required by a real complex
   handoff. Publish the final document to Confluence or link it in Jira only
   when the original request or a later approval names the exact content and
   destination. Use the owning publication capability and re-read the result.
7. Produce the release handoff in `references/release-handoff.md`.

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
- `BLOCKED`: verification, contract, version, repository, or release evidence is insufficient.
