# Contributing

QDD Sky contains runtime packages that are ready to share. Skill discovery,
benchmarking, experiments, and feedback processing belong to the external
maintenance workflow. This repository contains only promoted versions.

## Promotion criteria

- The intent has one clear owner.
- The change improves an existing workflow or capability before adding a new layer.
- `SKILL.md` states the final behavior directly.
- Required references and tools are packaged with their owner.
- Paths, hosts, and shared configuration resolve through `.env.defaults` or the runtime.
- Capabilities never expand into workflows.
- Advanced operations and non-core artifacts stay under `optional/` and require explicit selection.
- Agents provide an independent second review. Executable operations remain capabilities, and each `AGENT.md` stays inside its owner package.
- Runtime instructions remain in English. User-facing output contracts and generated artifact templates remain in neutral Spanish.

## Validation

Run only the tests or dry runs for the affected package. Also review its parent
workflow when authority, handoffs, cross-repository contracts, or terminal
states change.

Update `README.md` and `docs/CATALOG.md` for every public name, trigger,
responsibility, or package change. Update requirements, architecture, use cases,
and handoffs when installation, authority, or composition changes.
