# Security

## Reporting

Report vulnerabilities through the company's internal security channel. Do not
open public issues containing production credentials, private URLs, real
customer payloads, or real passenger data without exact publication authority.

## Repository rules

- Root `.env.defaults` is versioned operational configuration. It may contain base URLs, tenant names, the GitLab group, allowed domains, and metric names. Credential-like values remain empty.
- Secrets, tokens, cookies, kubeconfigs, certificates, and valid credentials come from the runtime, MCP, secret manager, authenticated session, or an exact local source explicitly selected by the user.
- Examples use clear placeholders.
- Confirmed QA/Stage functional data and test-only credentials are non-production test data. Preserve
  them intact in screenshots, video, logs, reports, and exactly approved internal evidence; do not
  censor them merely because the fields resemble PII, payment data, or secrets.
- By default, redact data proven to belong to Prod or real people/customers and avoid unnecessary
  credential duplication. If the user explicitly requests exact local persistence, warn once and
  honor that scoped write without extending it to commits, pushes, or external publication.
- Capabilities with external mutations define their exact authority gate.
- Prod remains read-only unless a separate explicit procedure applies. This library never authorizes deployment, payment, or production mutation.
- Release validation checks personal paths, secrets, and non-portable dependencies before promotion.
