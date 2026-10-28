# Low-budget execution mode

`budget_mode` controls how much optional exploration and repetition QDD performs.
It is independent of `execution_mode` (`automatic` or `manual`), the change's
complexity/risk, and the requested terminal outcome. The default is `standard`.

## Selection

- Use `low` when the current user request explicitly asks for low-budget,
  minimal-token, or low-consumption execution. That per-request choice overrides
  the workspace preference for this run only; do not rewrite preferences unless
  the user asks to save the setting.
- Otherwise read `budget_mode: standard | low` from the active workspace's
  `.sky-ai/preferences.md` when present. A missing or unknown value is
  `standard`; do not pause for setup.
- An explicit request for deeper review, broader QA, an audit, or a specific
  artifact takes precedence over `low` for that requested work.

## Preserve the requested result

Low-budget mode changes the **route**, not the terminal contract. Finish the
user's intended outcome (including a real MR when requested), and keep exact
output templates, authority gates, branch and remote read-back, data and
environment safeguards, immediate-consumer compatibility for changed
contracts, focused regression protection, one coherent diff review, and one
consolidated required validation. Do not label an unrun check PASS or infer
runtime/QA results from local tests. A failed required gate remains a blocker.

For an ordinary one-repository MR with no changed external contract, take the
short route: read the ticket and directly relevant files; identify the smallest
diff and its acceptance criteria; implement; add or update focused tests when
behavior changed; review the combined diff once; run one consolidated set of
repository-required checks; commit, push, read back the source, and create the
MR. Keep a compact in-context plan rather than a new plan artifact.

The independent ticket-delivery review and correction loop is a required gate,
including in low-budget mode. One independent review is sufficient when it has
no supported blocking findings. After a blocking correction, the failed case,
focused regression and independent re-review are required; they are not an
optional second pass. Do not repeat unchanged checks or unaffected repositories.

## Omit optional work when irrelevant

- Skip broad repository discovery, historical audits, unrelated architecture
  documents, and cross-service searches when the owner and changed boundary
  are already established. Read an architecture/knowledge source when it is
  needed to resolve ownership, an immediate consumer, or a cross-repository
  contract.
- Skip advisory TSTS diff/configuration review when TSTS is outside the request
  and no changed contract has a demonstrated TSTS dependency. If a changed
  shared path raises a concrete TSTS concern, record one concise non-blocking
  follow-up; do not inventory TSTS or require its runtime access for a QA/Stage
  MR. Explicit TSTS acceptance retains its required checks.
- Skip optional agents, a second review pass, extra test cases, broad logs,
  repeated remote reads, and presentation artifacts unless a concrete finding,
  required assurance gate, user request, or unresolved material risk calls for
  them. Reuse already verified identities and outputs within the same run.
- Do not create routine intermediate Markdown, duplicate summaries, or a
  separate spec when the existing ticket and current context define the work.
  Exact contracted deliverables requested by the user remain mandatory.

## Raise effort only where evidence requires it

If the actual change crosses repositories, alters a public payload/event,
payment or persistence behavior, involves Prod/release/tag work, or reveals a
specific failure, perform the necessary contract trace, focused tests, review,
and approval/validation gates for that boundary. Continue keeping unrelated
exploration out of scope. Explain the added work in one line; do not silently
promote the whole run to a broad audit or stop the authorized deliverable.

Workflow-specific examples:

| Outcome | Low-budget route | Never omit |
| --- | --- | --- |
| Ticket → MR | Known owner, focused files/tests, one review and final validation | Ticket scope, changed consumer contract, required checks, commit/push/MR read-back |
| Investigation | Smallest decisive read and one next cut | Environment/correlator certainty and evidence boundaries |
| Verification | Smallest sufficient case set | Candidate identity, real execution, exact result/evidence states |
| QA fix | Demonstrated failed cases plus targeted regression | Rooted fix, review, validation, re-test handoff |
| Release | Only artifacts required by the request | Release identity, contract/authority gates, exact tag/MR verification |

Do not claim a numeric token saving from the mode without measuring a comparable
run. The mode is a behavioral preference, not a permission to weaken a required
check or to downgrade a high-risk change to low complexity.
