# Installing QDD Sky

QDD Sky is a runtime library. The source is grouped by use case. Selected
skills are copied into a flat runtime directory.

## Selection

- With no selection, install the core set: all four workflows and their complete dependency closure.
- To install one common use case, select one workflow and its dependencies.
- For a bounded operation, select one or more capabilities and their dependencies.
- Install a package under `optional/` only when it is explicitly selected.
- When the runtime supports specialized agents, materialize the agents packaged by selected capabilities. The skills also work without them.

Typical destinations:

- Codex project runtime: `<workspace>/.agents/skills`
- Claude: the workspace skills directory configured for Claude

The destination is flat:

```text
<runtime>/
├── sky-take-ticket/
├── sky-refine-ticket/
├── sky-explore-code/
└── ...
```

The source containers `workflows/`, `capabilities/`, and `optional/` are not
copied to the runtime.

## Configuration

Copy `.env.defaults` to `<workspace>/.sky-ai/qdd.env`. It contains shared,
non-secret operational configuration. Sensitive values stay empty. Credentials
and authenticated sessions come from the MCP, secret manager, or runtime.

On first use, copy `templates/preferences.md` to
`<workspace>/.sky-ai/preferences.md`. Confirm automatic or manual mode with the
user. Keep `.sky-ai/` outside the local Git candidate.

## AI-assisted installation

Use this prompt with Codex or Claude:

```text
Install QDD Sky in this workspace.

SOURCE=<absolute-path-to-QDD_Sky>
SELECTION=<optional: workflow, capabilities, or explicit optional package>

1. Read SOURCE/INSTALL.md and the target workspace rules. Detect the current Git
   root, Codex or Claude, and its flat skills runtime. If there is more than one
   possible destination, stop and show the exact choices.
2. If SELECTION is empty, select all four packages under SOURCE/workflows.
   Otherwise select only the supplied names. Locate each SKILL.md and resolve
   dependencies.txt recursively.
3. Show one table with source, destination, and NEW / UPDATE / UNCHANGED status.
   Include:
   SOURCE/.env.defaults -> <workspace>/.sky-ai/qdd.env
   and, when missing:
   SOURCE/templates/preferences.md -> <workspace>/.sky-ai/preferences.md.
4. Request one approval for the exact NEW/UPDATE destinations.
5. Copy each complete skill package to RUNTIME/<skill-name>. Preserve executable
   permissions, keep the runtime flat, and preserve unrelated skills.
6. If a selected skill contains agent/*/AGENT.md and the runtime supports
   specialized agents, materialize that contract in the runtime-native format
   with the same name and read-only mode. Do not copy placeholder templates or
   force a model.
7. Copy the approved configuration and preferences. Sensitive qdd.env values
   remain empty.
8. Read back the copied destinations. Report installed, updated, unchanged,
   materialized agents, agents skipped because the runtime lacks support,
   omitted optional packages, and unresolved dependencies.
9. Use available MCPs and native connectors first. Use CLI/API only for missing
   deterministic operations. Use a browser only when the primary connector
   cannot produce required visual evidence.

Do not install standalone capabilities, optional packages, hooks, or global
configuration outside the selected closure. Packaged agents travel only with
their owner capability and are materialized only when supported.
```

## Agents

Agent contracts live inside their owner capability:

- `sky-trace-contract/agent/contract-trace-auditor`
- `sky-assess-qa-evidence/agent/qa-evidence-auditor`
- `sky-verify-release/agent/release-evidence-auditor`

The installer reads the single `AGENT.md` and generates the native Codex or
Claude profile. The runtime selects the model. Without agent support, the
capability applies the same contract inline.

## Updates

Repeat installation with the same selection. Show the diff before replacement
and preserve unrelated packages. Design changes, benchmarks, and improvement
promotion belong to the external maintenance workflow.
