# Kubernetes diagnostic output contract

Use this exact structure:

```markdown
## Diagnostics: <service> @ <environment>

**Status**: Running | CrashLoopBackOff | ...
**Restarts**: N
**Window**: last Xh

### Errors found

**[ERROR-1]** `<clean message without timestamps/hashes>`
- Frequency: N times  |  First: HH:MM  |  Last: HH:MM
- Representative line:
  ```
  <case-relevant QA/Stage log line>
  ```

### Probable cause
<1-2 lines, or `Not confirmed: <missing evidence>`>

### Next steps
1. <read-only next cut or operator action explicitly requiring approval>
```

For a valid empty result, write `No matching entries in the declared window`
under `Errors found`. For tool/access failure, state `NOT_EXECUTED` in the
status and name the failure class. Preserve confirmed QA/Stage functional test
data intact in the representative line; do not censor it because its shape
resembles personal, payment, or secret data. If a Prod/real-customer
contradiction appears, preserve it locally and report the environment failure.
Omit unrelated records for clarity. Never present a command draft as executed
evidence.
