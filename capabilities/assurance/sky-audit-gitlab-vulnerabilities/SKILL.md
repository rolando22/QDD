---
name: sky-audit-gitlab-vulnerabilities
description: 'Read and summarize current actionable GitLab vulnerability records for an exact Sky project. Use when SAST, dependency, container, or secret-detection findings are requested by state or severity. Do not use to scan local code, mutate findings or pipelines, modify dependencies, or claim absence when access or coverage is incomplete.'
---

# Audit GitLab Vulnerabilities

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Owner

Own the read-only GitLab vulnerability ledger view. Local remediation and code
review belong elsewhere.

## Procedure

1. Resolve exact GitLab project from explicit path or current remote.
2. Use a GitLab MCP when it exposes the complete vulnerability ledger and
   pagination required by the request. When that API is unavailable, record the
   missing capability and use `scripts/audit_vulnerabilities.py` for a
   deterministic paginated query:

   ```bash
   python3 scripts/audit_vulnerabilities.py \
     --project <project-id-or-encoded-path> \
     --report-type <type> \
     --severity <severity>
   ```

3. Query all pages of the requested report type and severity.
4. Default to actionable states (`detected`, `confirmed`) while retaining the
   user's explicit state filter.
5. Return table, count, or clean JSON as requested. JSON output must contain JSON
   only.
6. Include finding identity, severity, state, scanner/report type, location or
   dependency, detected version, and URL when available.
7. State report timestamp, access limitations, disabled/missing scanners, and
   whether pipeline-specific evidence was requested.

No findings is confirmed only when the query succeeded and the relevant scanner
coverage is known. Never mutate vulnerability state or pipeline configuration.
