# Composed execution envelope

`sky-verify-change` may pass this in context when a durable `test_plan.md` is not
justified. This is an internal execution contract, not a second public test-plan
format and not a Jira artifact.
`sky-create-test-pnr` may pass the same envelope for one explicitly requested paid-PNR
case; set `candidate.change` to `synthetic paid PNR` and
`candidate.repositories` to `[]` because there is no code candidate to verify.
The environment, created registry/PNR, exact payment authority, and observable
paid state remain mandatory.

```yaml
candidate:
  change: <ticket/change>
  repositories:
    - name: <repository>
      expected_identity: <sha/tag/image>
environment: <local|qa|tsts|stage|prod>
tool: <browser|curl>
results_root: <workspace-relative directory>
cases:
  - id: <TC-XX>
    description: <scenario>
    safety: <READ_ONLY|LOCAL_MUTATION|SHARED_MUTATION|PAYMENT_OR_EXTERNAL_EFFECT>
    preconditions: <required state>
    steps: <ordered executable or manual steps>
    expected_result: <observable result>
    evidence_required: <visual/runtime evidence>
    dependencies: <case IDs or none>
environment_variables:
  - <required variable name; never a secret value>
shared_setup: <fixtures/mocks/services and authority or none>
cleanup: <required teardown/read-back or none>
```

Validate candidate identity and environment before setup, except that the
synthetic paid-PNR case validates its created registry/PNR instead of a deployed
code candidate. Preserve case IDs and
order. Never infer authority from the presence of a setup step. Write the same
per-case results and consolidated summary as a file-backed run; record
`Execution input: composed envelope` in the local summary. The results root must
stay inside the active workspace and must not overwrite an unrelated run. If
any material field is missing, mark only its dependent cases `BLOCKED` and name
the field.
