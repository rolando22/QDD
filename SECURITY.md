# Security

## Reporting

Report vulnerabilities through the company's internal security channel. Do not
open public issues containing credentials, private URLs, real payloads, or
passenger data.

## Repository rules

- Root `.env.defaults` is versioned operational configuration. It may contain base URLs, tenant names, the GitLab group, allowed domains, and metric names. Credential-like values remain empty.
- Secrets, tokens, cookies, kubeconfigs, certificates, and valid credentials come only from the runtime, MCP, secret manager, or authenticated session.
- Examples use clear placeholders.
- Logs and evidence redact tokens, cookies, API keys, PII, and `BinarySecurityToken`.
- Capabilities with external mutations define their exact authority gate.
- Prod remains read-only unless a separate explicit procedure applies. This library never authorizes deployment, payment, or production mutation.
- Before promotion, the external maintenance workflow checks personal paths, secrets, and non-portable dependencies.
