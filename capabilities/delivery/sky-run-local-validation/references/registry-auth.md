# Safe private-registry readiness

Use this cut only when the repository declares a private registry or an
install/build fails with registry authentication evidence.

1. Read only the registry hostname and credential variable names referenced by
   repository configuration. Do not print an `.npmrc`, token, auth header, or
   resolved credential value by default.
2. Report each required variable as `SET`, `MISSING`, or `UNRESOLVED`.
3. If a non-mutating package-manager auth probe already exists, run it with
   normal verbosity and redact stderr before reporting. Do not enable debug,
   HTTP tracing, or config dumps.
4. Do not create/replace `.npmrc`, store a token, install dependencies, or switch
   registries as an implicit recovery from this check. Route an explicitly
   requested local credential persistence to `sky-check-npm-registry-auth`,
   whose scoped override permits it after one warning.
5. Return `READY`, `BLOCKED_AUTH`, or `NOT_APPLICABLE`. A missing credential is a
   setup blocker, not a code failure.
