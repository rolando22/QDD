# Output format contracts

QDD Sky treats explicitly declared output shapes as public compatibility
contracts. A capability owns the complete format in a versioned file under
`references/` or `templates/`; workflows load that capability and preserve the
artifact without shortening, renaming, or reordering it.

The machine-readable registry is
[`contracts/format-contracts.json`](../contracts/format-contracts.json). It
lists every public package and classifies it as:

- `exact`: the referenced headings, labels, order, tables, statuses, links,
  conditional sections, and authorization envelope are mandatory;
- `none`: the operation has no persistent or externally standardized output
  shape.

There is no implicit format. Adding a package requires adding it to the
registry. Adding or changing an exact format requires updating its owner
reference or template, every consumer, the golden assertions, and the public
documentation in the same change.

## High-risk standards

| Artifact | Owner | Canonical contract |
| --- | --- | --- |
| Repository `ARCHITECTURE.md` | `sky-document-repository-architecture` | `references/architecture-output-contract.md` |
| Cross-repository flow document | `sky-document-cross-repository-flow` | `references/flow-document-contract.md` |
| Knowledge-source assessment | `sky-consult-knowledge-source` | `references/knowledge-source-contract.md` |
| Technical specification | `sky-generate-technical-spec` | `templates/technical-spec.md` |
| MR description | `sky-create-mr` | `references/mr-description-contract.md` |
| GitLab MR review | `sky-review-code-change` | `references/review-output-contract.md` GitLab compatibility template |
| Jira QA evidence comment | `sky-publish-qa-evidence` | `references/jira-publication-contract.md` |
| Local QA execution record and summary | `sky-run-tests` | `references/result-contract.md` and `templates/` |
| QA test plan | `sky-plan-tests` | `templates/test-plan.md` |
| QA findings re-test handoff | `sky-fix-qa-findings` | `references/retest-handoff.md` |
| Jira Release and partial-release manifest | `sky-manage-jira-release` | `references/jira-release-contract.md` |
| Jira deploy Step | `sky-create-jira-deploy-step` | `references/jira-step-contract.md` |
| Release notes | `sky-write-release-notes` | `references/release-notes-contract.md` |
| Complex deploy document | `sky-write-deploy-doc` | `references/deploy-document-contract.md` |
| Release tag result | `sky-manage-release-tag` | `references/release-tag-contract.md` |

The Jira Step contract uses the organizational site, project, parent, issue
types, criticality field, and option IDs defined in
`docs/standards/sky-delivery-destinations.md`. It verifies those values against
current Atlassian metadata before a write. The owner has no personal default:
first use resolves the current account from Atlassian MCP or asks the user and
may persist only the confirmed account mapping in workspace-local preferences.

## Validation

Run the complete deterministic suite:

```bash
python3 scripts/run_tests.py
```

The repository-level format test proves that all public packages are
registered, every exact contract exists and is loaded by its owner, workflow
dependencies preserve ownership, high-risk golden markers retain their order,
and portable sources contain no personal defaults.
