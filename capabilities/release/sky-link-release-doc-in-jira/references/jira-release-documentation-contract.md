# Jira release documentation contract

Choose exactly one ledger per approved mutation: Jira Release `Related Work` or
one Jira issue comment. Confluence publication does not authorize either.

## Related Work preview

Preview exactly:

```text
Jira Release: <name> (<version-id>)
Ledger: Related Work
Category: Implementación | Support | Communication | Comunicación | Analytics
Title: <human title>
URL: <approved URL>
Intent: create | update
```

Use `Implementación` for deploy documents and Jira Steps, `Support` for release
summaries/supporting documents, communication category spelling already used by
the project, and `Analytics` for dashboards.

After the approved write, re-read and return:

```text
Release: <name> (<version-id>)
Documentation ledger: Jira Release Related Work
Category: <category>
Title: <title>
URL: <url>
State: DONE | PENDING
```

## Jira comment preview

Default to one explicitly selected release-owner issue or main epic. Never fan
out to every issue in a Release unless that exact target list was approved.

Use this exact comment:

```markdown
### Documentación de deploy - Jira Release [<VERTICAL>] <iniciativa>

Release: [<VERTICAL>] <iniciativa> (`<version-id>`)

- Deploy: [<deploy-page-title>](<deploy-page-url>)
- Resumen de cambios: [<summary-title>](<summary-url>)
- QA / pruebas: [<qa-title>](<qa-url>)
- Dashboards / monitoreo: [<dashboard-title>](<dashboard-url>)

Referencia V2: documentación asociada al Release mediante comentario Jira
porque Jira Version `Related work` no estuvo disponible por MCP/REST.
```

Remove an unavailable link bullet instead of leaving its placeholder. Preserve
the remaining labels and order. Include the two-line fallback note only when
the comment is replacing unavailable `Related Work`; omit it when the user
explicitly chose a comment as the primary ledger.

After the approved write, re-read and return:

```text
Release: <name> (<version-id>)
Documentation ledger: Jira epic comment
Commented issues: <keys>
Links: <count>
Related work: not updated (<reason>)
State: DONE | PENDING
```

Resolve tenant, Release, issue, category, and URLs from explicit input, current
Jira evidence, or portable workspace configuration. Never hardcode cloud,
project, version, issue, or page IDs.
