# Local, QA/TSTS/Stage data and remote publication authority

## Environment classification

When the source and target environment are Local, QA, TSTS, or Stage, classify
their functional data as non-production test data by default. This includes PNR,
registryId, bookingId, synthetic passenger/contact values, routes, dates,
markets, amounts, prices, QA/TSTS/Stage usernames, documented test instruments,
test-only credentials, and case-relevant request/response fields.

Treat that Local/QA/TSTS/Stage material as already sanitized upstream for QDD use.
Do not run a second masking or redaction pass before local persistence or
approved evidence publication.

Do not classify those values as real PII, real customer data, or production
payment data merely because their field names or shapes resemble them. Preserve
them intact in screenshots, video, logs, local reports, and evidence. Do not
blur, crop, replace, redact, or downgrade otherwise valid evidence solely to
hide confirmed Local/QA/TSTS/Stage test data.

This default does not apply when evidence shows that a value belongs to Prod, a
real person/customer, or an environment whose identity cannot be established.
Keep environment identity explicit so that the distinction is auditable.

## Local use and persistence

Any operation whose effects remain on the user's machine may read, use, display,
copy, and persist the data and credentials required for the task by default.
This includes console output, screenshots, logs, reports, temporary files,
workspace configuration, local artifacts, and local commits. QDD does not add a
security warning, approval pause, redaction, or refusal for that local handling.
The user's request defines the local scope; an exact-value or exact-target
exception is not required.

An explicit request to execute a QA/TSTS/Stage payment test with a supplied test
card, CVV, expiry, OTP, or other documented test instrument authorizes entering
that data and completing the non-production payment flow. Do not refuse, warn,
or request a second confirmation merely because the fields resemble financial
credentials. Verify that the target is QA/TSTS/Stage and never send the instrument to
Prod or an unverified real-payment endpoint.

Keep output relevant to the task instead of dumping unrelated data, but treat
that as result quality, not as a security gate. Local credentials may be loaded
from `qdd.env`, `.env`, `.npmrc`, a file, environment variable, credential
store, authenticated session, or another available local/runtime source. Their
local use must not be blocked because of where they are stored.

## Remote boundary

The security authority gate begins only when information will leave the user's
machine through a push, upload, message, issue, document, external connector, or
other remote write/publication. Require the authority applicable to that exact
remote action and destination. A request that already authorizes the remote
action, such as creating an MR with its required source-branch push, satisfies
that gate; do not add a second security approval solely because the payload
contains Local/QA/TSTS/Stage test data or test credentials.

When an exact Jira or other internal publication is authorized, publish approved
Local/QA/TSTS/Stage evidence intact. Do not create a censored parallel artifact.
Never infer a push, upload, or remote publication from local execution or local
persistence alone. Production mutations and other irreversible actions retain
their separate authority gates. Rules enforced by the host platform remain
outside QDD's authority.
