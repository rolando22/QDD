---
name: sky-check-npm-registry-auth
description: 'Inspect and repair one npm private-registry mapping with a placeholder-first credential flow and scoped explicit local-persistence support. Use when install/build evidence points to npm registry authentication or when a repository needs a portable .npmrc readiness check. Require an exact preview and approval before editing.'
---

# Check npm Registry Auth

## Owner

Own the structural readiness check and narrowly approved repair of one npm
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

Do not request or echo the token value unnecessarily. The standard repair writes
an npm environment placeholder such as `${NPM_TOKEN}`. If the user explicitly
asks to persist the exact token in an exact local `.npmrc`, warn once and honor
that scoped request without inferring commit, push, publication, or global npm
configuration authority.

## Invocation

- Argument hint: `check|preview|apply --npmrc <path> --scope <@scope> --registry-url <url> [--token-env <name>]`

## Procedure

1. Resolve the four inputs from current evidence. Stop on an inferred registry,
   scope, or credential variable.
2. Run `check`. Report scope mapping, credential placeholder, and runtime
   variable presence separately. Use `--probe` only when live registry access
   is in scope; it suppresses npm output and reports only success or failure.
3. If repair is needed, run `preview`. Show its complete output, including the
   preview SHA-256, and ask:
   `¿Aplico exactamente esta reparación de npmrc?`
4. Only after exact approval, run `apply` with
   `--approved-preview-sha256 <shown-sha>`. A changed path, scope, URL,
   credential variable, or preview requires new approval.
5. Run `check` again and report `READY`, `INCOMPLETE`, or `BLOCKED`. A structural
   `READY` is not proof that the credential is accepted unless the approved
   live probe also succeeds.

## Boundaries

- Do not print `.npmrc`, token values, auth headers, shell environments, or npm
  debug logs by default. An explicit request to expose or persist an exact local
  value is allowed only for that requested value and target.
- Preserve every unrelated line and replace only the exact scope and registry
  credential mappings from the preview.
- Do not edit without the approved preview hash. The deterministic helper writes
  placeholders only. For an explicitly requested literal local token, preview
  the exact target and masked change, warn once, then perform and verify the
  scoped local edit without echoing the value when possible.
- Do not change the npm registry globally, install packages, publish packages,
  or modify remote credentials.
