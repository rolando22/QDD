# TSTS impact of changes prepared on main/QA

Use this read-only check for a concrete code or configuration change destined
for `main`/QA when the same service or flow is also exercised in TSTS. The goal
is to keep both environments testable and identify what TSTS must verify or
adjust. APIM is one possible dependency, not a required surface or assumed cause.
It also supports a separately requested one-time audit of a named repository
and ref range. Do not scan every Sky repository or schedule periodic work by default.

TSTS is an additional environment, not a universal delivery gate. Run this
check only when the changed path plausibly runs in TSTS or the user explicitly
requests TSTS coverage. If the diff has no such path, record `NO_TSTS_IMPACT`
briefly and continue. `TSTS_CHANGE_REQUIRED` and `UNVERIFIED` are scoped
follow-ups: they do not block an authorized QA/Stage implementation, MR, or
verification by default. They become a gate only when the current request
explicitly includes TSTS acceptance or the same proven incompatible contract
also breaks an in-scope target. Missing TSTS access or configuration alone is
never a reason to stop independent QA/Stage work.

## Incremental check

1. Identify the exact repository, base/head refs, and any uncommitted candidate
   diff. Start with the changed-file list (`git diff --name-only <base>...<head>`
   plus the relevant working-tree diff), then inspect changed hunks and their
   immediate consumers. Include application code, contracts, config, flags,
   routes, subscriptions, deployment assumptions, and test fixtures only when
   the diff touches them. A code-only diff may still affect TSTS.
2. Trace the changed input or producer through its next consumer and observable
   behavior. Confirm whether the same path, dependency, or feature is used in
   TSTS. A changed APIM reference is a lead, not proof of an APIM platform
   change; verify any unversioned external setting from a scoped source.
3. For a shared path, compare required TSTS inputs and contracts with changed
   QA/main behavior. Resolve TSTS config from the owning repository's `.env.tsts`,
   current `configuration-tsts-k8s`, or another authoritative source only when
   relevant. Compare keys, routes, payloads, flags, permissions, and consumer
   expectations. Keep TSTS-specific hosts, IDs, credentials, and intentional
   differences distinct; never copy QA values blindly.
4. Record one result per changed behavior:
   `NO_TSTS_IMPACT`, `TSTS_ALREADY_ALIGNED`, `TSTS_CHANGE_REQUIRED`, or
   `UNVERIFIED`. Include the changed source/consumer, TSTS counterpart, expected
   test in QA and TSTS, evidence, and next owner action. A missing counterpart
   or inaccessible runtime is `UNVERIFIED`, not permission to create a manifest,
   claim that the environment is stable, or block unrelated work.
5. If TSTS needs a code/config/DevOps change, name its owning repository and
   owner. Edit only authorized scope; do not add or change a DevOps-owned
   manifest by default. Validate code/contract compatibility in both
   environments separately from deployed version and functional runtime
   results. A passing QA test alone never proves TSTS behavior.

## One-time historical review

For a backlog request, first choose the service list and baseline/date or MR
range. Process one service and its TSTS counterpart at a time with the same
incremental check, deduplicate repeated keys, and produce a bounded list of
confirmed corrections and unknowns. Reconcile that list with the responsible
owners before proposing edits. Prefer this one-time review before considering
a schedule; a daily full-environment diff would repeatedly surface intentional
environment differences and would not prove runtime failure.
