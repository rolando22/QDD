---
name: sky-triage-sabre
description: 'Operational SABRE/SWS/host triage: discovery, error signatures, and incident classification. Use when the user asks for SABRE, SWS, host, SabreSonic, LLSRQ, BinarySecurityToken, InvalidSecurityToken, 502/503/504, ECONNRESET, or provider intermitencia.'
disable-model-invocation: false
allowed-tools: Read, Bash(python3 *), Bash(glab api *), Bash(jq *), Bash(rg *)
---

# Triage SABRE

## Reference Loading

Read `references/discovery.md`, `references/classification.md`, and
`references/output-contract.md` completely. Use `references/seed-error-catalog.json` only as
a candidate catalog; promote a classification only with current runtime/repository evidence.
Preserve the exact triage output, certainty split, provider/CERT block, and P0-P3 priority semantics.

Then load the data-authority standard from the first path that exists:
`../../../docs/standards/data-authority.md` in the source tree or
`../_qdd-docs/standards/data-authority.md` in a flat installation. Preserve
confirmed QA/Stage test data in source evidence and exact local artifacts under
that standard.


## Invocation Metadata
- Argument hint: `'<log/error/servicio/trace_id>'`


Determine whether an error points to SABRE/SWS/host, session/token, external network/provider instability, a functional Sabre response, local parser/contract issues, or something unrelated.

Existing skills/memories are seed evidence only. Always be ready to rediscover repos and signatures from code, GitLab, logs, and runtime evidence.

## End-to-End Flow

### 1. Discovery as Tasks

Refresh local knowledge with:

```bash
python3 -B scripts/sabre_agent.py discover --workspace <workspace>
```

If remote search is approved/available:

```bash
python3 -B scripts/sabre_agent.py discover --workspace <workspace> --remote \
  --gitlab-group <group/subgroup>
```

`--gitlab-group` is required for remote discovery unless
`SKY_GITLAB_GROUP_PATH` is already provided by runtime/workspace configuration.
There is no built-in GitLab group fallback.

Discovery generates portable, local, non-versioned files under
`<workspace>/.sky-ai/work/sky-triage-sabre/` by default:

- `repo-index.json`: local/remote repo inventory with workspace-relative paths.
- `discovery-tasks.md`: actionable P0/P1/P2/P3 backlog.

Use `discovery-tasks.md` as the live queue: P0 direct host integrations first, then P1 remotes, then catalog enrichment.

Build a sanitized candidate catalog with:

```bash
python3 -B scripts/sabre_agent.py catalog --workspace <workspace>
```

This writes `<workspace>/.sky-ai/work/sky-triage-sabre/error-catalog.json`
without modifying packaged references or copying raw code snippets. Use
`--repo-index <path>` and `--catalog <path>` only for an explicitly selected
portable artifact. Entries start as `candidate`; promote to `confirmed` only
with runtime evidence.

### 2. Quick Triage

For raw log/error text:

```bash
python3 -B scripts/sabre_agent.py triage --workspace <workspace> --log-text "$ARGUMENTS"
```

With known service:

```bash
python3 -B scripts/sabre_agent.py triage --workspace <workspace> \
  --service send-receipt-ms --log-text "$ARGUMENTS"
```

Triage defaults to the repo index/catalog in the local work directory. It also
accepts `--repo-index <path>` and `--catalog <path>` for an explicit pair. Seed
resources always resolve relative to the packaged script; no environment
variable may redirect the package root.

With a trace ID, classify the supplied evidence and hand off the exact trace,
service and time context to `sky-query-dynatrace` when canonical DQL or a live
Dynatrace cut is still needed. For QA/Stage/TSTS Kubernetes evidence, hand off
the service and correlator to `sky-inspect-k8s-workload`. This capability never
generates a second DQL or kubectl recipe; those operations remain owned by their
specialized capabilities.

## Classification Hints

| Signal | Likely bucket |
| --- | --- |
| `InvalidSecurityToken`, `USG_INVALID_SECURITY_TOKEN`, `BinarySecurityToken` | Session/token/auth issue with host/Sabre. |
| `LLSRQ`, `SabreSonic`, `ITINERARY REQUIRED` | Functional Sabre/host response; inspect previous request context. |
| `ERR.SSW.PRICING.UNABLE_TO_REPRICE`, `Unable to reprice` in `handlePurchaseDetailBnplClientExecution` | Functional SWS/Sabre pricing response; inspect BNPL purchase/reprice before frontend or polling changes. |
| `502`, `503`, `504`, `ECONNRESET`, `ECONNABORTED`, `socket hang up` across services | Provider/network instability if correlated in time. |
| Same error in one service only | Local parser, contract, config, or retry behavior. |
| Missing field in Sabre response | Distinguish warning/missing optional data from functional failure. |

## Evidence Rules

Return evidence by type:

- Repo/path evidence.
- Runtime log evidence.
- Deployment/config evidence.
- Inference.

Do not collapse these into one narrative. If a repo is missing locally, state it as missing and, if needed, use GitLab search/clone skills.

## Inline Evidence Map (Conditional)

Include a compact Mermaid evidence map when the triage crosses at least three
systems/hops or when the distinction between local code, SWS/SABRE, and provider
behavior depends on an evidence gap.

Use service/system names as nodes and label each relevant edge:

- `🟢 Confirmed`: correlated request, response, trace, code path, or runtime evidence.
- `🟡 Inference`: indirect timing/signature correlation only.
- `⚪ Not verified`: the request, provider receipt, response, parser, or downstream effect is missing.
- `🔴 Contradicted`: the observed response or contract disproves the working hypothesis.

```mermaid
flowchart LR
    A["Sky caller"] -->|"🟢 Confirmed: outbound request"| B["SWS integration"]
    B -.->|"🟡 Inference: correlated timeout window"| C["SABRE / host"]
    C -.->|"⚪ Not verified: no provider response"| D["Business result"]
```

After the map, identify the last confirmed hop, the first uncertain or
contradicted hop, and the next concrete owner plus its required input. Keep node
and edge labels compact while preserving case-relevant confirmed QA/Stage test
identifiers. Omit unrelated payload fields and data proven to belong to Prod or
real people/customers. Omit the diagram when a single error signature already
classifies the case without a multi-hop trace.

## Provider / CERT Report

When the user asks to report, escalate, or share a SABRE/CERT problem with another team, always leave a compact report block after the triage. This applies especially for QA/STAGE issues involving:

- `ERR.SSW.*`, `DEADLINE_EXCEEDED`, `Unable to reprice`, `SabreSonic`, `LLSRQ`.
- `InvalidSecurityToken`, `USG_INVALID_SECURITY_TOKEN`, `BinarySecurityToken`.
- 502/503/504, stream timeout, socket timeout, or cross-service intermitencia.

Include the fields that are present in logs:

- Environment and UTC time window.
- Service/deployment names.
- Endpoint/Sabre URL.
- RegistryId, PNR, `x-session-context-id`, `x-client-id`.
- `DCSESSIONID`, `ConversationId`, and, by default, only the status
  `BinarySecurityToken: PRESENTE/REDACTED` when the issue is session/token related.
- `application-id`, `errorCode`, fault code, remote address, and HTTP status.
- A short summary of the exact provider-facing symptom.

The standard compact report avoids duplicating `BinarySecurityToken`,
`Authorization` Bearer, `X-API-Key`, and internal-service token values. This
does not alter the original QA/Stage evidence, block use of test-only
credentials, or forbid an explicit user request to persist an exact value at an
exact local target. Preserve case-relevant QA/Stage functional fields; omit
unrelated payload data and protect values proven to belong to Prod or real
people/customers.

The triage script now emits a `Provider/CERT report` block automatically when log text or a log file is provided:

```bash
python3 -B scripts/sabre_agent.py triage --workspace <workspace> \
  --service booking-management --file /tmp/sabre.log
```

## Output

Use `references/output-contract.md` as the only output format. Preserve its exact hypothesis,
confidence, `Evidence` block, conditional evidence map, likely bucket, next cuts, recommended next
skill, and conditional provider/CERT block. Keep certainty distinctions inside that standard
envelope; do not replace it with parallel `Confirmed`/`Missing evidence` sections.

## Quality Rules

- Do not assume old memories cover all SABRE cases.
- Keep generated indexes, discovery tasks, and catalogs in the workspace-local
  work directory; never update packaged references during runtime discovery.
- Keep every local repository/path in generated indexes relative to the declared
  workspace.
- Do not publish internal catalogs or raw snippets outside private Sky context.
- Prefer discovery/catalog scripts over hand-maintained lists when knowledge is stale.
- Treat repeated multi-service timeout/503/504 windows as possible provider instability, but verify timing.
- Treat one-service repeat failures as likely local until evidence says otherwise.
- For provider handoff requests, optimize for searchable IDs and timestamps over long narratives.
