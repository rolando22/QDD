# MR Description Contract

Every Sky delivery MR with a known Jira ticket uses this exact body:

```markdown
## 📌 Descripción
<concise final-change summary>

## 🔗 Enlace a la incidencia
[Jira - <PROJECT-123>](<configured-jira-browse-base>/<PROJECT-123>)
```

The heading text, emoji, order, blank lines, and link label are part of the
contract. Do not rename, translate, reorder, or add sections.

## Description Content

Use two to four concise bullets when more than one final change must be stated.
A short paragraph is valid for one cohesive change. Include only the final
business/code outcome present in the commits.

Do not include:

- validation commands or results, test/build output, pipelines, or job status;
- local paths, worktrees, temporary files, branch/ref/hash reports, tags,
  source-ref snapshots, force operations, or release mechanics;
- implementation diaries, discarded approaches, agent process, handoff notes,
  QA/deploy reports, or standalone operational sections.

## Ticket Handling

- Normalize the display key to uppercase and validate `PROJECT-123`.
- Resolve the Jira browse base from runtime configuration. Never hardcode a
  personal or workspace-specific URL.
- When the explicitly authorized MR has no ticket, omit the entire
  `## 🔗 Enlace a la incidencia` section. Keep `## 📌 Descripción` unchanged;
  never fabricate a key or link.
