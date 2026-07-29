# Safe private-registry readiness

Use this cut only when the repository declares a private registry or an
install/build fails with registry authentication evidence.

1. Read only the registry hostname and credential variable names referenced by
   repository configuration. Never print an `.npmrc`, token, auth header, or
   resolved credential value.
2. Report each required variable as `SET`, `MISSING`, or `UNRESOLVED`.
3. If a non-mutating package-manager auth probe already exists, run it with
   normal verbosity and redact stderr before reporting. Do not enable debug,
   HTTP tracing, or config dumps.
4. Never create/replace `.npmrc`, store a token, install dependencies, or switch
   registries from this check.
5. Return `READY`, `BLOCKED_AUTH`, or `NOT_APPLICABLE`. A missing credential is a
   setup blocker, not a code failure.
