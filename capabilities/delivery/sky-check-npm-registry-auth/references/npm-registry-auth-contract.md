# npm registry authentication contract

## Commands

```text
scripts/check-npm-registry-auth.sh check \
  --npmrc <path> --scope <@scope> --registry-url <url> --token-env <name> [--probe]

scripts/check-npm-registry-auth.sh preview \
  --npmrc <path> --scope <@scope> --registry-url <url> --token-env <name>

scripts/check-npm-registry-auth.sh apply \
  --npmrc <path> --scope <@scope> --registry-url <url> --token-env <name> \
  --approved-preview-sha256 <sha256>
```

The exact preview contains target file, scope mapping, credential mapping with
an environment placeholder, file mode, unrelated-line preservation, and a
SHA-256 over those planned values. `apply` recomputes and verifies the hash.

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
must not emit configuration lines or credential values.

## Repair semantics

- Normalize the registry URL to one trailing slash.
- Scope line: `<@scope>:registry=<normalized-url>`.
- Credential line: `//<registry-host-and-path>:_authToken=${<token-env>}`.
- Replace only lines whose keys exactly match those two keys.
- Append a missing mapping, preserve all unrelated bytes as lines, write
  atomically, and set mode `0600`.
- Never create a backup containing credentials and never delete the file.

An existing literal-token line is replaced without displaying its prior value.
The generated file contains only the environment placeholder.

## Explicit local-value override

The deterministic helper remains placeholder-only. When the user explicitly
requests that an exact token be persisted in an exact local `.npmrc`, this
contract does not turn that choice into a blocker. Show a masked preview of the
target and scope, warn once, then use a scoped local file edit and verify the
mapping without printing the value. This authority does not include global npm
configuration, commit, push, publication, or reuse in another target.
