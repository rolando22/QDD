# QDD Sky architecture

## Purpose

QDD Sky provides instructions and tools for real development work. The
distribution contains workflows, capabilities, packaged read-only agents, and
the shared configuration required to use them.

```text
QDD_Sky/
├── .env.defaults
├── workflows/
├── capabilities/
│   ├── delivery/
│   ├── qa/
│   ├── runtime/
│   ├── release/
│   └── assurance/
├── optional/
│   ├── advanced/
│   ├── deliverables/
│   ├── html/
│   ├── presentations/
│   └── visual/
├── docs/
│   ├── knowledge-source/
│   │   ├── SkyDocs/
│   │   └── flows/
│   └── standards/
├── contracts/
├── agents/
├── scripts/
├── templates/
├── tests/
├── README.md
├── INSTALL.md
├── AGENTS.md
└── CLAUDE.md
```

Each package may contain its own `references/`, `scripts`, `agent/`,
`templates`, `assets`, `fixtures`, or `tests`. Deterministic tools and
specialized reviewers stay with their owner capability.

Explicit output formats stay with the capability that owns the artifact. A
workflow consumes that capability and preserves the emitted format; it does not
replace the template with a shorter handoff or rename its fields. The
repository-level `contracts/format-contracts.json` registry classifies every
public package as `exact` or `none` and is validated together with the package
references.

The versioned knowledge source has two non-overlapping artifact roots:

- `docs/knowledge-source/SkyDocs` contains one `ARCHITECTURE.md` per repository;
- `docs/knowledge-source/flows` contains one end-to-end document per business flow, grouped by its
  owner domain.

Source packages resolve them through `../../../docs/knowledge-source/...`; flat installed packages
resolve the installer copy through `../_qdd-docs/knowledge-source/...`. No personal, absolute,
environment-configured, or external documentation root is part of this contract.

Portable team standards live under `docs/standards` and are installed beside
the knowledge source at `../_qdd-docs/standards`.

The versioned QDD memory seed and stable manifest live at
`docs/memory/qdd-sky.md` and `docs/memory/qdd-sky.seed.json`. Both are packaged
under `../_qdd-docs/memory/`. `sky-seed-native-memory` is an installation/update
operation, never a workflow dependency: it previews idempotent changes, writes
only the `qdd-sky/*` namespace through a verified provider adapter, and proves
each write by reading the complete provider record back. Installation asks
for Codex, Claude, Engram, or none independently from the skills runtime.
Claude writes native auto-memory topics and index. Codex appends native ad-hoc
notes and reports SUBMITTED_PENDING_CONSOLIDATION; its host-wide storage only
carries contextual project scope. Engram retains project-scoped MCP records.
Other providers remain inactive until their contracts are verified.

The provider owns indexing, consolidation when applicable, and retrieval. QDD creates no
workspace mirror, startup context injection, or recurring workflow lookup.
Retired IDs remain in the manifest without automatic deletion. Only the active
Markdown and manifest are packaged. Comparison drafts, validation procedures,
and captured synthetic evidence live under `docs/maintenance/memory/` and are
not installed, injected, or read by QDD workflows.

## Public layers

### Workflow

A workflow orchestrates one complete common outcome:

- ticket or bug through a real MR
- read-only investigation
- adaptive verification
- release preparation
- QA finding remediation and focused re-test handoff

It selects only the required capabilities and returns an observable terminal
state. Readiness is internal and does not create routine checkpoints.

#### Workflow completeness invariant

A workflow owns its complete user-visible outcome even when every operation is
implemented by a separate capability. Splitting an operation never permits the
workflow to omit, duplicate, or silently stop before a required stage. A
capability returns control to the workflow after its bounded operation; it does
not absorb the next stage or change the workflow terminal state.

| Workflow | Required ordered outcome | Terminal owner |
|---|---|---|
| `sky-take-ticket` | Read Jira ticket and relevant parent/links → resolve repositories and contracts → create or reconstruct ticket branches → implement production change → write focused tests → review and correct → run realizable local validation → commit → push/read back source through MR creation → create/read back every required MR | `sky-take-ticket`: `MR_READY` or an explicit blocker |
| `sky-investigate-issue` | Establish environment/symptom/correlators → select only the necessary code/runtime/contract cuts → separate evidence from inference → identify last confirmed, first failed when proven, and first unverified hop | `sky-investigate-issue`: `INVESTIGATED` or `BLOCKED` |
| `sky-verify-change` | Verify candidate identity → plan the smallest sufficient cases → create separately authorized fixture when required → execute → collect bounded runtime evidence → assess evidence → optionally publish the exact approved Jira evidence → aggregate independent states | `sky-verify-change`: overall `PASS`, `FAIL`, or `BLOCKED` |
| `sky-fix-qa-findings` | Read one QA iteration → classify findings → correct production code and focused tests → review/correct → run realizable local validation → commit/push existing branches → return the exact focused re-test set | `sky-fix-qa-findings`: `RETEST_READY`, `PARTIAL`, `BLOCKED`, or `FAILED`; overall QA PASS returns to `sky-verify-change` |
| `sky-prepare-release` | Consume verified change evidence → resolve Jira Release/ticket manifest → prepare release notes/branch when needed → update metadata → validate → commit → create requested MR/tag → verify release → draft or publish only separately authorized promotion artifacts | `sky-prepare-release`: `RELEASE_READY`, `TAG_PUBLISHED`, or `BLOCKED` |

The workflow may skip only a stage that is explicitly conditional and not
applicable. It must report the skipped condition. A required stage that cannot
run produces a concrete blocker; it never disappears because the owning
capability is unavailable.

`budget_mode: low` selects a shorter path through optional reads, checks and
artifacts. It does not change the required ordered outcome, capability owners,
exact output formats, or terminal state rules. It is separate from the risk or
complexity of the change and from automatic/manual execution mode.

### Capability

A capability executes one bounded public intent and stops. It can run directly
or as part of a workflow. It never expands into a workflow.

### Agent

An agent provides an independent read-only review of a primary result produced
by its owner capability. It is not a separate public API and inherits no
mutation authority.

An operation remains a capability when it acts, owns a terminal state, or is a
normal part of a workflow. Use an agent only when independent review is the
main value.

Packaged agents:

- `contract_trace_auditor`: challenges a completed contract trace
- `qa_evidence_auditor`: decides whether promotion evidence is sufficient
- `release_evidence_auditor`: challenges a fresh release-verification bundle
- `mobile_evidence_auditor`: challenges a completed mobile run's evidence

Invoke agents manually or through a declared assurance gate. They do not select
themselves or repeat primary discovery. Owner capabilities work without
multi-agent support.

### Optional package

No core component installs or activates an optional package:

- `sky-rebuild-tag-chain`: explicit advanced tag-chain reconstruction
- `sky-create-html-explainer`: local self-contained HTML
- `sky-package-spike-deliverable`: packaged spike handoff
- `sky-create-presentation`: local presentation deliverable
- `sky-create-illustrated-explainer`: illustrated local explainer

### Format contract

A format contract is a versioned `references/` or `templates/` artifact that
defines an externally recognizable result: for example an MR body, Jira QA
evidence, a Jira deploy Step, `ARCHITECTURE.md`, a cross-repository flow, `test_plan.md`, a per-case test
result, or release documentation.

- `exact`: headings, order, labels, tables, statuses, links, and conditional
  sections are compatibility requirements;
- `none`: the operation has no persistent or externally standardized shape.

Only the owner capability changes an exact contract. Workflows may add internal
handoff metadata outside the artifact, but cannot collapse or reformat it.

## Composition

```mermaid
flowchart LR
    U["Request"] --> W["Workflow"]
    U --> C["Direct capability"]
    W --> C
    C -. "assurance gate" .-> A["Packaged read-only agent"]
    C --> M["MCP or native connector"]
    C --> T["Deterministic CLI/API"]
    C --> B["Browser for uncovered visual evidence"]
```

- Workflow → capability
- Capability → capability only through a declared dependency
- Capability → workflow is not allowed
- Workflow → workflow is not allowed
- Core → optional is not allowed

## Language

Source instructions and technical contracts use direct English. The operational
glossary in `docs/CATALOG.md`, user-facing responses, and generated artifacts
use neutral Spanish by default so responsibilities and handoffs are explicit to
their users. Templates for emitted results therefore keep Spanish labels. Code,
commands, identifiers, exact system values, and required external field labels
remain unchanged.

## Flat runtime

The source is grouped for maintainability. During installation, each package
containing `SKILL.md` is copied to `<runtime>/<skill-name>/`.
`dependencies.txt` defines its closure.

Agents are materialized from the single `AGENT.md` inside their owner
capability. The installer uses the runtime-native format and does not force a
model. Shared configuration is copied from `.env.defaults` to
`.sky-ai/qdd.env`.
