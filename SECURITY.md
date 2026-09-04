# Security

## Reporting

Report vulnerabilities through the company's internal security channel. Do not
open public issues containing production credentials, private URLs, real
customer payloads, or real passenger data without exact publication authority.

## Repository rules

- Root `.env.defaults` is versioned operational configuration. It may contain base URLs, tenant names, the GitLab group, allowed domains, and metric names. Credential-like values remain empty.
- Secrets, tokens, cookies, kubeconfigs, certificates, and valid credentials come from the runtime, MCP, secret manager, authenticated session, or an exact local source explicitly selected by the user.
- Examples use clear placeholders.
- Local, QA, and Stage functional data and test-only credentials are non-production test data. Preserve
  them intact in screenshots, video, logs, reports, and exactly approved internal evidence; do not
  censor them merely because the fields resemble PII, payment data, or secrets.
- Local read, use, display, and persistence of required data and credentials is allowed by default,
  including local configuration, artifacts, and commits. Do not add a security warning, approval
  pause, redaction, or refusal. Security authority starts at push, upload, or another remote write;
  require authorization for that exact remote action and destination without recensoring approved
  Local/QA/Stage evidence.
- A supplied QA/Stage test card, CVV, expiry, OTP, or documented test instrument may be entered and
  used to complete an explicitly requested non-production payment test without a second warning or
  confirmation. It must not be sent to Prod or an unverified real-payment endpoint.
- Capabilities with external mutations define their exact authority gate.
- Prod remains read-only unless a separate explicit procedure applies. This library never authorizes
  deployment or production mutation. An explicitly requested QA/Stage payment test is allowed under
  the test-instrument rule above.
- Release validation checks personal paths, secrets, and non-portable dependencies before promotion.
