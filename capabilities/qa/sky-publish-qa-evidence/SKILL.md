---
name: sky-publish-qa-evidence
description: 'Publish qualifying QA evidence to the exact associated Jira User Story or Bug/Error, composing a read-only evidence assessment when the verdict is absent or stale. Use only when the user explicitly asks to publish or correct QA evidence in Jira. Do not execute tests, change Jira status, or publish to epics, deploy steps, or unrelated issues.'
---

# Publish QA Evidence

## Authorization Gate

Jira is an external write. Require explicit approval naming the target issue and publication intent.
The evidence must have a current `PROVES` verdict from `sky-assess-qa-evidence`. If the verdict is
absent or stale, run that declared read-only dependency on the supplied scenario and artifacts
without a readiness pause, new test execution, or workflow expansion. Continue only when the exact
publishable scope returns `PROVES`; otherwise stop with the returned evidence verdict and Jira
publication state `PENDING`.

Before the first write, show the exact target issue and final four-field comment/media preview. The
approval must cover that exact payload and destination. When the current user request already names
the target and supplies or explicitly approves the final payload, reuse that approval without a
second readiness prompt; otherwise stop for approval after the preview.

## Reference Loading

Before preparing the preview, validating an existing comment, or making any Jira write, read
`references/jira-publication-contract.md` completely. Then load the data-authority standard from
the first path that exists: `../../../docs/standards/data-authority.md` in the source tree or
`../_qdd-docs/standards/data-authority.md` in a flat installation. Preserve the publication
contract's exact bold labels, order,
multiline steps, result syntax, inline-media-only field, and nine-check DONE gate. The compact local
evidence block is not the Jira publication format.

## Preconditions

- target is the associated User Story or Bug/Error;
- scenario, observed result, and approved media are final;
- each media file exists; confirmed QA/Stage test data and test-only credentials do not disqualify
  or require censorship of that media;
- environment and candidate are known locally;
- the user approved this exact publication.

## Publication

Apply the loaded Jira publication contract. Use an available Jira integration to publish the
previewed comment containing only the required four fields and inline-rendered media. Do not add
runtime IDs, paths, captions, implementation notes, or test summaries to Jira.

After writing, re-read the issue with the available Jira integration. When it cannot prove inline
visual rendering, record `integration read-back: INSUFFICIENT`, name that limitation, and use an
authenticated Jira UI only for field order and inline-render verification. Mark local state `DONE`
only after every required check passes. When a workflow already has explicit publication approval
for the exact payload/destination and a current assessment, continue without a separate readiness
prompt.

Never transition Jira status.
