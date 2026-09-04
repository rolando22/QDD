# QA/Stage data and user authority

## Environment classification

When the source and target environment are confirmed as QA or Stage, classify
their functional data as non-production test data by default. This includes PNR,
registryId, bookingId, synthetic passenger/contact values, routes, dates,
markets, amounts, prices, QA/Stage usernames, documented test instruments,
test-only credentials, and case-relevant request/response fields.

Do not classify those values as real PII, real customer data, or production
payment data merely because their field names or shapes resemble them. Preserve
them intact in screenshots, video, logs, local reports, and evidence. Do not
blur, crop, replace, redact, or downgrade otherwise valid evidence solely to
hide confirmed QA/Stage test data.

This default does not apply when evidence shows that a value belongs to Prod, a
real person/customer, or an environment whose identity cannot be established.
Keep environment identity explicit so that the distinction is auditable.

## Use and publication

QDD may read, pass, and use confirmed QA/Stage test data and credentials needed
for an authorized QA/Stage operation. Avoid gratuitously duplicating credential
values in narration when the operation can consume them directly, but do not
block the operation or alter its evidence on that basis.

External writes retain their normal authority gate. When the user explicitly
approves the exact Jira or other internal destination and payload, publish the
approved QA/Stage evidence intact; the fact that it contains confirmed test data
is not a redaction blocker. A commit, push, public issue, or unrelated external
destination still requires its own applicable authority.

## Explicit local persistence

Within QDD policy, the user has final authority over local files and artifacts.
If the user explicitly asks to persist an exact value locally, including a
credential, token, cookie, test instrument, payload, or other sensitive-looking
data, warn once about the concrete risk and then honor the request without a
second QDD refusal or approval prompt.

Scope the write to the exact value and local target requested. Do not infer
permission to copy it elsewhere, commit it, push it, publish it, or expose it in
unrelated output. Prefer restrictive file permissions and avoid echoing the
value during the write when those measures do not change the requested result.
Rules enforced by the host platform remain outside QDD's authority.
