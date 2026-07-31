---
name: sky-publish-mr-review
description: 'Publish an already rendered standard review as one GitLab MR comment after the user approves the exact body and destination. Use only when the user asks to post or publish the review. Do not generate new findings, edit the MR, approve it, merge it, or post without exact approval.'
---

# Publish MR Review

## Owner

Own one approved GitLab MR comment and its read-back. `sky-review-code-change`
owns review analysis and the exact MR review format.

## Procedure

1. Require a completed review rendered from
   `../sky-review-code-change/references/review-output-contract.md` using the GitLab
   MR compatibility template.
2. Resolve and read the exact GitLab project, MR IID, URL, source/target branch,
   state, and current head SHA. Refuse an ambiguous IID without a project.
3. Show the complete comment body and destination. Ask exactly:
   `¿Publico esta revisión como comentario en <project>!<iid>?`
4. Continue only after explicit approval for that exact body and destination.
   A prior request to review is not publication approval.
5. Use the available GitLab connector first and a deterministic `glab`/API call
   only when needed. For the fallback, use
   `scripts/mr-review-helper.sh inspect <mr-url>` during validation and
   `scripts/mr-review-helper.sh preview <mr-url> <body-file>` before approval.
   After approval, pass both preview identities to
   `scripts/mr-review-helper.sh post <mr-url> <body-file> <expected-head-sha> <approved-body-sha256>`.
   Post one comment; never split or duplicate it.
6. Read back comment ID, URL when available, author, body, MR IID, project, and
   head SHA. Return `DONE`, `BLOCKED`, or `NOT_EXECUTED`.

## Boundaries

- Do not change the rendered headings, translate the body, add automation
  branding, or append process notes.
- Do not approve, merge, close, reopen, assign, label, or otherwise edit the MR.
- Never publish a review generated for a different MR head without showing the
  drift and obtaining a refreshed review.
- Never expose credentials or temporary files in the result.
- The helper accepts a full MR URL so project and IID cannot depend on the
  current checkout. Its structured read-back is evidence for the terminal
  status; command exit alone is not.
