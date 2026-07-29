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
│   └── html/
├── docs/
├── templates/
├── README.md
├── INSTALL.md
├── AGENTS.md
└── CLAUDE.md
```

Each package may contain its own `references/`, `scripts`, `agent/`,
`templates`, `assets`, `fixtures`, or `tests`. Deterministic tools and
specialized reviewers stay with their owner capability.

## Public layers

### Workflow

A workflow orchestrates one complete common outcome:

- ticket or bug through a real MR
- read-only investigation
- adaptive verification
- release preparation

It selects only the required capabilities and returns an observable terminal
state. Readiness is internal and does not create routine checkpoints.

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

Invoke agents manually or through a declared assurance gate. They do not select
themselves or repeat primary discovery. Owner capabilities work without
multi-agent support.

### Optional package

No core component installs or activates an optional package:

- `sky-rebuild-tag-chain`: explicit advanced tag-chain reconstruction
- `sky-create-html-explainer`: local self-contained HTML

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

Source instructions and repository documentation use direct English.
User-facing responses and generated artifacts use neutral Spanish by default.
Templates for emitted results therefore keep Spanish labels. Code, commands,
identifiers, exact system values, and required external field labels remain
unchanged.

## Flat runtime

The source is grouped for maintainability. During installation, each package
containing `SKILL.md` is copied to `<runtime>/<skill-name>/`.
`dependencies.txt` defines its closure.

Agents are materialized from the single `AGENT.md` inside their owner
capability. The installer uses the runtime-native format and does not force a
model. Shared configuration is copied from `.env.defaults` to
`.sky-ai/qdd.env`.

## Maintenance

The distribution contains only shareable runtime content. Authoring,
benchmarking, sanitization, telemetry, and feedback processing stay outside
QDD Sky. They promote reviewed changes into this repository.
