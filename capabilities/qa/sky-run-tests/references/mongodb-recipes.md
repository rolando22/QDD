# MongoDB verification recipes

Resolve collection, database, identifier field, and expected state from current
schema/repository evidence. Never assume names from a business symptom.

Use exactly one credential source selected by the environment plan:

- local: repository-owned Docker Compose configuration and its declared test
  variables;
- QA/Stage: the exact approved runtime variable named by the plan, for example
  `MONGO_QA_URI` or `MONGO_STAGE_URI`;
- PROD: no direct database operation from this capability.

Do not invent a URI or credential. If the planned runtime variable is missing,
inspect equivalent authorized local/runtime sources before returning a blocker.
An explicit user request may select an exact local credential source or persist
the value locally under the loaded data-authority standard.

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

Record the query shape, environment, correlator, expected value, observed value,
and timestamp. Preserve case-relevant fields from confirmed QA/Stage test
records, including synthetic identity/contact and payment-shaped values. Do not
copy unrelated records. Protect connection material or data proven to belong to
Prod or real people/customers unless the user explicitly requests an exact local
persistence target.

Fixture insertion/deletion is allowed only when the test plan declared an
isolated fixture, exact identity, authority, and cleanup. Keep those mutations
in the case-specific plan; these verification recipes never authorize them.
