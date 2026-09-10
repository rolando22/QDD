# Installing QDD Sky

QDD Sky is a runtime library. The source is grouped by use case. Selected
skills are copied into a flat runtime directory.

There are two ways to install it. This document describes the granular path:
select packages and copy them into a runtime yourself, or have Codex or Claude
do it. For a prebuilt package instead, install the plugin —
`scripts/build_plugins.py` applies these same rules mechanically and publishes a
root that Claude Code, Codex, and OpenCode can each install.

## Selection

- With no selection, install the core set: all five workflows and their complete dependency closure.
- Install `sky-seed-native-memory` as installation support with every
  selection, never as a workflow dependency.
- To install one common use case, select one workflow and its dependencies.
- For a bounded operation, select one or more capabilities and their dependencies.
- Install a package under `optional/` only when it is explicitly selected.
- When the runtime supports specialized agents, materialize the agents packaged by selected capabilities. The skills also work without them.

Typical destinations:

- Codex project runtime: `<workspace>/.agents/skills`
- Claude: the workspace skills directory configured for Claude

### Claude invocation hints

`argument-hint` is Claude runtime metadata, not part of the portable skill
frontmatter contract. A source package that needs a structured invocation
declares one exact line under its invocation metadata:

```markdown
- Argument hint: `<exact hint>`
```

When installing that package for Claude, add
`argument-hint: <exact hint>` to the copied `SKILL.md` frontmatter. Preserve the
declared value literally and read it back after copying. Never infer a hint from
examples, prose, filenames, or previous installations. When the declaration is
absent, omit `argument-hint`.

For Codex and other runtimes, do not inject Claude-only frontmatter. Keep the
portable declaration in the skill body so required invocation syntax remains
available to every runtime.

The published plugin is the one exception, and a deliberate one. Codex and
OpenCode resolve a repository root rather than a per-runtime directory, so those
runtimes necessarily share one `skills/` tree with Claude and it carries
`argument-hint` for all of them. Runtimes that do not read the
field ignore it, and the portable declaration still stays in the skill body. The
rule above is unchanged for this granular install path, where each runtime gets
its own destination and the field costs nothing to omit.

### Codex skill metadata

When a selected package contains `agents/openai.yaml`, copy it with the complete
package. It is Codex runtime metadata and must preserve `interface.display_name`,
`interface.short_description`, `interface.default_prompt`, and
`policy.allow_implicit_invocation` literally. Do not derive those values from
the skill prose, rename `$skill-name` in the prompt, or turn an explicit
mutating capability into an implicit invocation. Claude and other runtimes
ignore this Codex-only file.

The destination is flat:

```text
<runtime>/
├── sky-take-ticket/
├── sky-refine-ticket/
├── sky-explore-code/
├── _qdd-docs/
│   ├── knowledge-source/
│   │   ├── SkyDocs/
│   │   └── flows/
│   ├── standards/
│   └── memory/
│       ├── qdd-sky.md
│       ├── qdd-sky.seed.json
│       └── qdd-sky-beta.md
└── ...
```

The source containers `workflows/`, `capabilities/`, and `optional/` are not
copied to the runtime.

The versioned knowledge tree is the exception to skill-package
flattening: copy `docs/knowledge-source/` to
`<runtime>/_qdd-docs/knowledge-source/`. Skills resolve it through the relative
paths `../_qdd-docs/knowledge-source/SkyDocs` and
`../_qdd-docs/knowledge-source/flows`; no absolute or user-specific knowledge
path is configured.

Versioned team standards follow the same portable rule: copy `docs/standards/`
to `<runtime>/_qdd-docs/standards/`. Skills resolve those files through
`../_qdd-docs/standards/`; do not replace them with personal preferences.

Copy `docs/memory/` to `<runtime>/_qdd-docs/memory/`. The Markdown and
`qdd-sky.seed.json` are portable seed sources, not a second memory store. Do
not mirror them under `.sky-ai`, inject them into startup context, or make a
workflow retrieve them.

During installation or update, `sky-seed-native-memory` may import the active
records once into a verified project-scoped provider. Engram MCP is currently
the only supported adapter. Preview every ADD, UPDATE, UNCHANGED, CONFLICT, and
RETIRED state and include the exact provider, project, and records in the
installation approval before applying it. If no verified adapter exists,
report `NOT_ACTIVATED_UNSUPPORTED`, perform zero memory writes, and leave the
packaged seed available for a future adapter. Never seed `qdd-sky-beta.md`.

## Configuration

Copy `.env.defaults` to `<workspace>/.sky-ai/qdd.env`. It contains shared,
non-secret operational configuration. Sensitive values may stay empty or be
populated from an available local/runtime source. Local use and persistence of
credentials is allowed by default without a warning or approval pause. This
does not authorize a push, upload, or other remote publication.

On first use, copy `templates/preferences.md` to
`<workspace>/.sky-ai/preferences.md`. Confirm automatic or manual mode with the
user. Keep `.sky-ai/` outside the local Git candidate.

Before requesting credentials or configuring an MCP, read
[docs/INTEGRATIONS.md](docs/INTEGRATIONS.md). It contains the current official
setup links, minimum GitLab scopes, Atlassian and Dynatrace endpoints, and the
read-only installation preflight. Request only the integrations used by the
selected dependency closure. Avoid asking the user to paste a token into the
installation prompt when a direct local/runtime source is available.

## AI-assisted installation

Use this prompt with Codex or Claude:

```text
Install QDD Sky in this workspace.

SOURCE=<absolute-path-to-QDD_Sky>
SELECTION=<optional: workflow, capabilities, or explicit optional package>

1. Read SOURCE/INSTALL.md, SOURCE/docs/REQUIREMENTS.md,
   SOURCE/docs/INTEGRATIONS.md, every `references/installation.md` included by the selected
   packages, and the target workspace rules. Detect the current Git
   root, Codex or Claude, and its flat skills runtime. If there is more than one
   possible destination, stop and show the exact choices.
2. If SELECTION is empty, select all five packages under SOURCE/workflows.
   Otherwise select only the supplied names. In both cases, also select
   SOURCE/capabilities/assurance/sky-seed-native-memory as installation
   support. Locate each SKILL.md and resolve dependencies.txt recursively.
   Never add the memory seeder to a workflow dependency file.
3. Show one table with source, destination, and NEW / UPDATE / UNCHANGED status.
   Include:
   SOURCE/docs/knowledge-source -> RUNTIME/_qdd-docs/knowledge-source
   SOURCE/docs/standards -> RUNTIME/_qdd-docs/standards
   SOURCE/docs/memory -> RUNTIME/_qdd-docs/memory
   SOURCE/.env.defaults -> <workspace>/.sky-ai/qdd.env
   and, when missing:
   SOURCE/templates/preferences.md -> <workspace>/.sky-ai/preferences.md.
   Separately run the memory seeder in `plan` mode. Show its provider, project,
   seed version, and every `ADD / UPDATE / UNCHANGED / CONFLICT / RETIRED`
   record. A missing or unsupported provider is
   `NOT_ACTIVATED_UNSUPPORTED`, not a blocker for QDD installation.
   Separately show every integration required by the selected closure as
   READY / MISSING_OPTIONAL / BLOCKED_REQUIRED / DEFERRED / NOT_SELECTED.
   Offer setup, but allow the user to defer it or use another installation
   method. Kubernetes defaults to NOT_SELECTED and is offered only when a
   Kubernetes-dependent capability was selected. Use read-only identity or
   metadata checks; do not validate access by performing a write. Suggest available plugins or
   connectors named by a selected package's installation reference, but never install one
   automatically. When that reference marks a browser as not required, do not suggest it.
4. Request one approval for the exact NEW/UPDATE destinations and, when the
   memory plan has writes, its provider, project, and `ADD`/`UPDATE` IDs.
5. Copy each complete skill package to RUNTIME/<skill-name>. Copy the complete
   versioned knowledge tree to RUNTIME/_qdd-docs/knowledge-source and the
   versioned team standards to RUNTIME/_qdd-docs/standards. Copy the packaged
   memory to RUNTIME/_qdd-docs/memory. Do not create or update any
   `<workspace>/.sky-ai/memory/` mirror.
   Preserve executable permissions, keep skill packages
   flat, and preserve unrelated skills and documentation. For a Claude
   destination, materialize only an
   exact `argument-hint` declared by the package as specified above; never
   infer one. Do not inject Claude-only frontmatter into Codex packages. For a
   Codex destination, preserve any package `agents/openai.yaml` exactly and
   read back its implicit-invocation policy.
6. If a selected skill contains agent/*/AGENT.md and the runtime supports
   specialized agents, materialize that contract in the runtime-native format
   with the same name and read-only mode. Do not copy placeholder templates or
   force a model.
7. Copy the approved configuration and preferences. Local `qdd.env` values may
   include the credentials needed by the selected capabilities without a
   security warning or additional approval.
8. Apply the approved native-memory plan through `sky-seed-native-memory`, then
   read every changed provider record back as its contract requires. A partial
   provider failure does not activate a fallback or rewrite unrelated memory.
   Read back the copied destinations, including the knowledge-tree document
   count, `_qdd-docs/memory/qdd-sky.md`, `_qdd-docs/memory/qdd-sky.seed.json`, every
   Claude `argument-hint`
   materialized from a package declaration, and every Codex
   `agents/openai.yaml` implicit-invocation policy. Report
   installed, updated, unchanged,
   materialized agents, agents skipped because the runtime lacks support,
   omitted optional packages, unresolved dependencies, and missing integrations.
   Link the relevant official setup section from SOURCE/docs/INTEGRATIONS.md.
   Local credentials may be supplied through any available authorized source;
   do not block, warn, or censor local use because a value is plaintext.
9. Use available MCPs and native connectors first. Use CLI/API only for missing
   deterministic operations. Use a browser only when the primary connector
   cannot produce required visual evidence.
10. Treat every named tool or recipe as a proven default, not a closed
    allowlist. Before reporting BLOCKED, try or rule out equivalent safe
    in-scope routes and report the indispensable remaining prerequisite.
11. Preserve Local/QA/Stage functional test data and test-only credentials
    intact in screenshots, logs, local reports, and exactly approved internal
    evidence. Do not censor them from field shape alone.

Do not install standalone capabilities, optional packages, hooks, or global
configuration outside the selected closure, except the declared
`sky-seed-native-memory` installation support. Packaged
agents travel only with their owner capability and are materialized only when
supported.
```

## Agents

Agent contracts live inside their owner capability:

- `sky-trace-contract/agent/contract-trace-auditor`
- `sky-assess-qa-evidence/agent/qa-evidence-auditor`
- `sky-verify-release/agent/release-evidence-auditor`
- `sky-run-mobile-app/agent/mobile-evidence-auditor`

The installer reads the single `AGENT.md` and generates the native Codex or
Claude profile. The runtime selects the model. Without agent support, the
capability applies the same contract inline.

## Updates

Repeat installation with the same selection. Show the diff before replacement
and preserve unrelated packages.
