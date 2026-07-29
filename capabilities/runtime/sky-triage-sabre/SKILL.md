---
name: sky-triage-sabre
description: 'Classify supplied SABRE, SWS, host, provider, session, token, timeout, or functional-response evidence. Use for LLSRQ, SabreSonic, InvalidSecurityToken, 502/503/504, ECONNRESET, host errors, or provider handoff drafts. Do not run broad repository discovery, update catalogs, expose tokens, implement fixes, or expand into full incident diagnosis.'
---

# Triage SABRE

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Contract

Classify the supplied evidence into one of:

- functional SABRE/SWS/host response;
- session/token/authentication;
- provider/network instability;
- local parser/contract/configuration;
- unrelated or insufficient evidence.

Existing signatures are hints, never runtime truth.

## Procedure

1. Extract environment, service, time window, endpoint, status, trace/correlation IDs, and exact
   sanitized error.
2. Distinguish an internal adapter/network failure from an observed provider response.
3. Require time correlation across services before calling an event provider intermittency.
4. Treat one-service repetition as local until contrary evidence exists.
5. Identify the last confirmed provider-facing hop and next decisive log/query/code cut.

Read `references/classification.md` for non-exhaustive hints.

## Safety

Redact authorization values, API keys, `BinarySecurityToken`, session tokens, personal data, and full
customer/provider payloads. A provider/CERT handoff is a local draft unless the user explicitly
authorizes its destination and content.

## Output

Return hypothesis, confidence, confirmed evidence, inference, missing evidence, classification, and
next cuts. Do not write discovery tasks or catalog files during triage.
