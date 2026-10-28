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

Credential-like variables remain empty in distributed files. A private workspace `qdd.env`, MCP,
secret manager, local file, authenticated session, or runtime may provide credentials during
execution. Capabilities may declare a current authoritative source and an in-memory resolver in
their package references. Local read, use, display, and persistence is allowed by default without a
security warning or approval pause. Push, upload, and other remote writes retain their exact
authority gates.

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
| Ticket delivery and correction | An independent reviewer that did not author the change, Python 3 for the local review-loop checker, and current review/re-test/validation artifacts |
| Native QDD memory seed | Python 3 plus the selected native destination: initialized Codex ad-hoc extension, enabled Claude auto memory, or Engram MCP. Choosing none skips import; unsupported destinations remain inactive. |
| Jira and Confluence | Configured Atlassian MCP |
| GitLab | GitLab MCP; Git, `glab`, or API for unsupported operations |
| Grafana application logs | Already configured read-only Grafana MCP when authenticated to every access layer, or an authorized browser session through Azure SSO and conditional Cloudflare Access; verify environment source/labels and use a bounded query |
| Kubernetes | Kubernetes MCP or `kubectl`, correct context, GCloud, and VPN |
| Dynatrace | Read-only Dynatrace MCP; API or authenticated session when the MCP cannot execute DQL |
| Browser and UI | Controllable browser for functional testing or visual evidence; `sky-perfect-ui` also requires an approved Figma node or traceable visual reference, deterministic fixture, and loaded target font |
| Mobile app and UI | Mobile repository checkout, platform simulator/emulator tooling (Xcode/Android SDK), and a mobile-automation MCP for autonomous driving |
| TypeScript and frontend | Node.js and the package manager declared by the repository |
| RabbitMQ | Code and configuration, plus read-only broker access when applicable |
| SABRE and SWS | Authorized operational evidence and access |
| Test PNR | Python 3, exact QA/TSTS/Stage API and direct-registry host allowlists, and a private populated `qdd.env` or verified key source; paid PNR also needs a verified non-Prod DeUna browser flow and a departure date more than 15 days away |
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
- Local, QA, and Stage functional data, including test-only credentials and synthetic identity,
  contact, payment, and business fields, is preserved intact and is not classified as real PII or
  production data from shape alone.
- Local handling of required data and credentials is not security-gated, including local artifacts
  and commits. Security authorization applies only when information leaves the machine through a
  push, upload, message, issue, document, connector, or other remote write/publication.

## Environment access

- Dynatrace can be queried without VPN when its session or integration is available.
- Kubernetes and MongoDB require authenticated GCloud access and VPN in the current Sky environment.
- A query that was not executed returns `NOT_EXECUTED`. It is never treated as negative evidence.

## Result requirements

- `MR_READY`: independent review, resolved blocking findings, current `REVIEW_LOOP_ACCOUNTED`, source branches, commits, final validation, verified push, and real MRs.
- QA `PASS`: deployed candidate, executed case, and proven observable effect.
- `RELEASE_READY`: verified functional content, metadata, topology, and requested artifacts.
- `TAG_PUBLISHED`: unambiguous publication request and freshly read remote refs.

Capabilities with scripts include their own focused instructions and tests.
Consumers do not need to run a central library test suite.
