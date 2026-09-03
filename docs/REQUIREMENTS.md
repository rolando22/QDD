# Requirements

QDD Sky installs only the selected packages. Each workflow or capability
declares its concrete dependencies. A local operation does not require every
integration in the catalog.

## Shared configuration

`.env.defaults` contains non-secret operational configuration:

- Atlassian, GitLab, and Dynatrace base URLs;
- GitLab group and host;
- QA, TSTS, and Stage Kubernetes contexts;
- Dynatrace and RabbitMQ fields and metrics;
- allowlisted hosts for synthetic PNR creation.

Resolution order:

1. variables provided by the runtime;
2. `<workspace>/.sky-ai/qdd.env`;
3. the distribution `.env.defaults`;
4. `BLOCKED_CONFIG` with the missing variable names.

Credential-like variables remain empty in distributed files. A private workspace
`qdd.env`, MCP, secret manager, or runtime provides credentials only during execution. Capabilities
may declare a current authoritative source and an in-memory resolver in their package references;
the resolver must never persist or print the retrieved value.

## Integrations

See [INTEGRATIONS.md](INTEGRATIONS.md) for official setup links, minimum GitLab
scopes, MCP endpoints, and the read-only readiness preflight. The table below
defines capability requirements; it does not authorize creating credentials or
granting every listed integration during installation.
Any integration may be deferred or installed through another valid method.
Kubernetes is optional at installation and is requested only for a selected
Kubernetes-dependent capability.

| Surface | Requirement when used |
|---|---|
| Local repository | Git and a checkout of the target repository |
| Jira and Confluence | Configured Atlassian MCP |
| GitLab | GitLab MCP; Git, `glab`, or API for unsupported operations |
| Kubernetes | Kubernetes MCP or `kubectl`, correct context, GCloud, and VPN |
| Dynatrace | Read-only Dynatrace MCP; API or authenticated session when the MCP cannot execute DQL |
| Browser and UI | Controllable browser for functional testing or visual evidence |
| Mobile app and UI | Mobile repository checkout, platform simulator/emulator tooling (Xcode/Android SDK), and a mobile-automation MCP for autonomous driving |
| TypeScript and frontend | Node.js and the package manager declared by the repository |
| RabbitMQ | Code and configuration, plus read-only broker access when applicable |
| SABRE and SWS | Authorized operational evidence and access |
| Test PNR | Python 3, allowlisted QA or Stage target, either a private populated `qdd.env` or authenticated `glab` for in-memory subscription resolution, and a fresh Turnstile token; a controllable browser enables autonomous acquisition, with a protected token-file fallback |
| Optional HTML | Node.js and Playwright |

The knowledge source is not an external integration. The distribution contains repository
architectures under `docs/knowledge-source/SkyDocs` and cross-repository flows under
`docs/knowledge-source/flows`; installation copies both beneath `_qdd-docs/knowledge-source` beside
the flat skill packages. Skills resolve those trees only through their documented relative paths.

Every integration uses its available native MCP or connector first. CLI or API
covers deterministic operations the connector does not expose. A browser is
used when the primary connector cannot produce required visual evidence.

## Authority

- Required Jira, GitLab, Kubernetes, and Dynatrace reads are part of the request
  when access exists.
- Jira, Confluence, and Google Docs writes require an exact preview and approval.
- Commit, source-branch push, and MR creation are included in `sky-take-ticket`.
- Merge, deploy, PROD, restart, rollback, replay, payment, and tag rewrite
  require separate explicit authority.
- Tokens, cookies, API keys, `BinarySecurityToken`, and PII are always redacted.

## Environment access

- Dynatrace can be queried without VPN when its session or integration is available.
- Kubernetes and MongoDB require authenticated GCloud access and VPN in the current Sky environment.
- A query that was not executed returns `NOT_EXECUTED`. It is never treated as negative evidence.

## Result requirements

- `MR_READY`: source branches, commits, final validation, verified push, and real MRs.
- QA `PASS`: deployed candidate, executed case, and proven observable effect.
- `RELEASE_READY`: verified functional content, metadata, topology, and requested artifacts.
- `TAG_PUBLISHED`: unambiguous publication request and freshly read remote refs.

Capabilities with scripts include their own focused instructions and tests.
Consumers do not need to run a central library test suite.
