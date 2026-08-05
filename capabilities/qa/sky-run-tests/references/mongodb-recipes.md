# MongoDB verification recipes

Resolve collection, database, identifier field, and expected state from current
schema/repository evidence. Never assume names from a business symptom.

Use exactly one credential source selected by the environment plan:

- local: repository-owned Docker Compose configuration and its declared test
  variables;
- QA/Stage: the exact approved runtime variable named by the plan, for example
  `MONGO_QA_URI` or `MONGO_STAGE_URI`;
- PROD: no direct database operation from this capability.

Do not fall back from a missing runtime variable to a hardcoded URI, copied
configuration value, or credential printed in chat.

Read-only verification examples:

```javascript
db.getCollection('<collection>').findOne(
  { '<business-id-field>': '<correlator>' },
  { '<required-field>': 1, _id: 0 },
)
```

```javascript
db.getCollection('<collection>').countDocuments({
  '<business-id-field>': '<correlator>',
  '<state-field>': '<expected-state>',
})
```

Record the sanitized query shape, environment, correlator, expected value,
observed value, and timestamp. Do not print connection strings, credentials,
whole customer documents, payment data, or unrelated records.

Fixture insertion/deletion is allowed only when the test plan declared an
isolated fixture, exact identity, authority, and cleanup. Keep those mutations
in the case-specific plan; these verification recipes never authorize them.
