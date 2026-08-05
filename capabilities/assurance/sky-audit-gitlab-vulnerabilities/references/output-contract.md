# GitLab vulnerability output contract

Select exactly one mode.

## `table`

```markdown
| Severity | State | Report type | Finding | File/package | Version | URL |
| --- | --- | --- | --- | --- | --- | --- |
| critical | detected | sast | [title] | `src/file.ts` | — | [GitLab](<url>) |
```

After the table, report:

```text
Project:
Filters:
Actionable findings:
Report timestamp:
Scanner coverage:
Access limitations:
```

Use `—` only when GitLab returned no value. No findings is a confirmed zero only
when the query and scanner coverage succeeded.

## `count`

```text
Project:
Filters:
Total actionable: N
critical: N
high: N
medium: N
low: N
info: N
unknown: N
Report timestamp:
Scanner coverage:
Access limitations:
```

Omit zero severity rows only when the user requested a compact count.

## `json`

Emit one valid JSON object and no surrounding Markdown or prose:

```json
{
  "project_id": "<id>",
  "filters": {
    "report_type": "sast",
    "severity": "critical",
    "states": ["confirmed", "detected"]
  },
  "count": 0,
  "by_severity": {},
  "findings": [],
  "report_timestamp": "<ISO-8601>",
  "scanner_coverage": "<known, partial, or unknown>",
  "access_limitations": []
}
```

The deterministic script may normalize GitLab's raw response to this stable,
non-secret schema. Do not claim this normalized mode is GitLab raw JSON.
