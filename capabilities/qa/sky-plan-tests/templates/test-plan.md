# Test Plan - [Feature Name]

Epic: [EPIC-KEY]
Environment: [local / qa / stage / prod]
Risk level: [permissive / moderate / conservative]
Base URL: [URL]
Endpoint under test: [endpoint]
Tool: [browser / curl]
Date: YYYY-MM-DD

## Environment Profile

| Resource | Availability | Access |
| --- | :---: | --- |
| Database | yes/warn/no | command or N/A |
| App logs | yes/warn/no | command, Loki query, or N/A |
| External service control | yes/warn/no | docker stop / coordinate / forbidden |
| Test data seed | yes/warn/no | allowed / isolated fixtures / forbidden |

## Evidence Conventions

[For QA/STAGE, plan the complementary read-only surfaces that apply: frontend visual result,
runtime logs, and persisted state. Name exact correlators such as timestamp, PNR, registryId,
itinerary, or amount. Distinguish operational corroboration from the required real photo/video.
For a backend-only case with no user-visible result, explicitly plan a real QA/STAGE runtime or
database capture that directly shows the entity, result, environment, and correlation time. Never
plan local logs/databases, fixtures, source code, or automation output as publishable evidence.]

## Test Data Setup

[Only if persisted state is involved. Include local and qa/stage commands; never include prod seed.
Name fixture creation, read-back, cases that share it, and exact cleanup action without secrets.]

## External Dependencies

[Only if the flow depends on other services. Explain local, QA, and Stage/Prod handling. Name any
shared service or mock startup once and its teardown action.]

## Agent Capabilities

[State what the agent can verify automatically in the selected tool/env.]

## Case Summary

| ID | Group | Case | Safety | Automation |
| --- | --- | --- | :---: | :---: |
| TC-01 | Main flow | [description] | ALL / NO PROD / INFRA | yes / semi / manual |

## Group N - [Name]

### TC-XX - [Case description] [ALL / NO PROD / INFRA]

Preconditions:
- [condition]

Manual steps:
1. [step]
2. [step]

Expected evidence:
- Request: [method URL]
- Response: [status/body]
- DB/log/UI evidence: [details]
- Required real photo/video: [executed test and observable functional result]

Acceptance criteria:
- [ ] [criterion]

Request (Postman/Insomnia):
[method, URL, headers, JSON body]

Verification script:
[browser or curl script, with env-aware DB/log checks]

Manual-only evidence:
[tool-specific instructions when automation is unsafe]

## Execution Checklist

[Only ALL cases in Prod; include excluded NO PROD/INFRA cases as pending.]

## Environment Variables

| Variable | local | qa | stage | prod |
| --- | --- | --- | --- | --- |
| BASE_URL | localhost | QA URL | STAGE URL | PROD URL |
| MONGO_CONN | docker URI | MONGO_QA_URI | MONGO_STAGE_URI | N/A |
