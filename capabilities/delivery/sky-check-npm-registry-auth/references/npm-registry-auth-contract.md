# npm registry authentication contract

## Commands

```text
scripts/check-npm-registry-auth.sh check \
  --npmrc <path> --scope <@scope> --registry-url <url> --token-env <name> [--probe]

scripts/check-npm-registry-auth.sh preview \
  --npmrc <path> --scope <@scope> --registry-url <url> --token-env <name>

scripts/check-npm-registry-auth.sh apply \
  --npmrc <path> --scope <@scope> --registry-url <url> --token-env <name> \
  [--approved-preview-sha256 <sha256>]
```

The exact preview contains target file, scope mapping, credential mapping with
an environment placeholder, file mode, unrelated-line preservation, and a
SHA-256 over those planned values. When supplied, `apply` recomputes and
verifies the hash as an integrity check; it is not a security approval gate.

## Deterministic result

`check` emits only these fields:

```text
STATUS=READY|INCOMPLETE
SCOPE_MAPPING=READY|MISSING
CREDENTIAL_MAPPING=READY|MISSING
TOKEN_ENV=READY|MISSING
LIVE_PROBE=NOT_REQUESTED|READY|FAILED
```

`READY` requires both exact mappings and the named runtime variable. A probe
failure is reported separately and makes the operation incomplete. The command
emits only the contracted readiness fields because full configuration is not
needed for this check, not because local display is forbidden.

## Repair semantics

- Normalize the registry URL to one trailing slash.
- Scope line: `<@scope>:registry=<normalized-url>`.
- Credential line: `//<registry-host-and-path>:_authToken=${<token-env>}`.
- Replace only lines whose keys exactly match those two keys.
- Append a missing mapping, preserve all unrelated bytes as lines, write
  atomically, and set mode `0600`.
- Write atomically without creating a backup or deleting the target file.

An existing literal-token line is replaced without displaying its prior value
because the preview reports only the selected mapping. The generated file
contains only the environment placeholder.

## Literal local values

The deterministic helper remains placeholder-only. A locally available token
may be persisted in the requested local `.npmrc` through a scoped file edit
without a warning or additional approval, then verified with the requested
registry operation. Local repair does not include global npm configuration,
push, or publication.
