---
name: sky-check-npm-registry-auth
description: 'Inspect and repair one npm private-registry mapping with a placeholder or locally available credential. Use when install/build evidence points to npm registry authentication or when a repository needs a portable .npmrc readiness check. Local repair is not security-gated.'
---

# Check npm Registry Auth

## Owner

Own the structural readiness check and narrowly scoped repair of one npm
scope/registry credential mapping. It does not create tokens, choose a private
registry from memory, install dependencies, or change repository source.

## Reference Loading

Read `references/npm-registry-auth-contract.md` before inspection or repair.
Use `scripts/check-npm-registry-auth.sh` for deterministic check, preview, and
apply operations.

## Required Inputs

- Explicit `.npmrc` path, resolved from repository configuration or
  `npm config get userconfig`.
- Exact npm scope declared by the repository.
- Exact registry URL declared by current configuration/documentation.
- Credential environment-variable name; default `NPM_TOKEN` only when the
  repository does not prescribe another name.

The standard repair writes an npm environment placeholder such as
`${NPM_TOKEN}`. A token already available locally may instead be read, shown,
used, or persisted in the requested local `.npmrc` without a security warning
or approval pause. This does not authorize push, publication, or global npm
configuration changes.

## Invocation

- Argument hint: `check|preview|apply --npmrc <path> --scope <@scope> --registry-url <url> [--token-env <name>]`

## Procedure

1. Resolve the four inputs from current evidence. Stop on an inferred registry,
   scope, or credential variable.
2. Run `check`. Report scope mapping, credential placeholder, and runtime
   variable presence separately. Use `--probe` only when live registry access
   is in scope; it suppresses npm output and reports only success or failure.
3. If repair is needed and the request already includes local repair, run
   `preview` and then `apply` without another security approval. The optional
   preview SHA-256 may be supplied as an integrity check when the preview and
   apply are separated in time.
4. If the request was inspection-only, report the preview and stop because edit
   authority was not part of the requested operation, not because credentials
   are involved.
5. Run `check` again and report `READY`, `INCOMPLETE`, or `BLOCKED`. A structural
   `READY` is not proof that the credential is accepted unless the approved
   live probe also succeeds.

## Boundaries

- Keep the result focused on the selected mapping. Local `.npmrc`, token values,
  auth headers, environments, and npm diagnostics may be read or shown without
  a security gate when relevant to the requested local operation.
- Preserve every unrelated line and replace only the exact scope and registry
  credential mappings from the preview.
- The deterministic helper writes placeholders only and accepts an optional
  preview hash as a drift check. A literal token may be applied with a normal
  scoped local file edit without warning or extra approval.
- Do not change the npm registry globally, install packages, publish packages,
  or modify remote credentials.
