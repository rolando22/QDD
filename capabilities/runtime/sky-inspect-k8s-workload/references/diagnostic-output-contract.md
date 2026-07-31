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
  <redacted log line>
  ```

### Probable cause
<1-2 lines, or `Not confirmed: <missing evidence>`>

### Next steps
1. <read-only next cut or operator action explicitly requiring approval>
```

For a valid empty result, write `No matching entries in the declared window`
under `Errors found`. For tool/access failure, state `NOT_EXECUTED` in the
status and name only the redacted failure class. Never present a command draft
as executed evidence.
