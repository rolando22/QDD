---
name: sky-audit-gitlab-vulnerabilities
description: 'Read and summarize current actionable GitLab vulnerability records for one exact Sky project. Use for SAST, dependency, container, or secret-detection findings by state or severity. Never scan local code, mutate findings/pipelines/dependencies, or claim absence when access or scanner coverage is incomplete.'
disable-model-invocation: false
allowed-tools: Bash(glab *), Bash(jq *), Bash(column *)
---

# sky-audit-gitlab-vulnerabilities - GitLab Security Vulnerabilities

## Invocation Metadata

- Argument hint: `<project-id-or-path> [report-type] [severity] [output]`

Read-only GitLab ledger capability. Resolve the exact project from an explicit path/ID or the
current repository remote. Local remediation and source-code review belong to other capabilities.

## Behavior

Query every page of the requested vulnerability report. Default to actionable states `detected`
and `confirmed`; preserve an explicit state filter. Include finding ID/title, severity, state,
report type/scanner, file or dependency, detected version, and GitLab URL when returned.

Use a GitLab integration when it exposes the complete paginated ledger. Otherwise run the packaged
deterministic adapter and record the missing integration capability.

## Invocation

```bash
python3 -B scripts/audit_vulnerabilities.py \
  --project <project-id-or-encoded-path> \
  --report-type <type> \
  --severity <severity>
```

## Parameters

### `report_type` (default: `sast`)

`all`, `sast`, `dependency_scanning`, `container_scanning`, or `secret_detection`.

### `severity` (default: `critical`)

`all`, `critical`, `high`, `medium`, `low`, `info`, or `unknown`.

### `output` (default: `table`)

`table`, `count`, or `json`. The script emits the stable normalized JSON source; render table/count
from that object. JSON mode must contain one JSON object and no surrounding prose.

## Examples

```text
sky-audit-gitlab-vulnerabilities                         # critical actionable SAST findings, table
sky-audit-gitlab-vulnerabilities sast critical          # critical SAST findings
sky-audit-gitlab-vulnerabilities dependency_scanning all
sky-audit-gitlab-vulnerabilities all all count
sky-audit-gitlab-vulnerabilities sast high json
```

## When to use

Use for current GitLab security findings, scanner breakdown, severity counts, or an auditable
project vulnerability snapshot. Do not substitute this for a local security/code review.

## Requirements

- authenticated read access to the exact GitLab project;
- successful pagination for the requested scope;
- current scanner coverage evidence before calling an empty result a confirmed zero.

## Technical notes

Read `references/output-contract.md` completely before rendering. Preserve the selected mode,
labels, fields, ordering, timestamps, coverage, and access limitations. The packaged script never
mutates GitLab. Never change finding state, pipeline configuration, dependencies, or lockfiles.
