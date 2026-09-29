# TSTS configuration impact

Use this read-only check for a concrete code or configuration change. It also
supports a separately requested one-time audit of a named repository and ref
range. Do not scan every Sky repository or schedule periodic work by default.

## Incremental check

1. Identify the exact repository, base/head refs, and any uncommitted candidate
   diff. Start with the changed-file list (`git diff --name-only <base>...<head>`
   plus the relevant working-tree diff). Read only changed hunks in configuration
   surfaces: `.env*`, application config modules, YAML, feature flags, APIM route
   or subscription-key names, and code that changes a config key's consumer.
   A code change with no config-contract effect ends as `NO_TSTS_IMPACT`.
2. Extract only changed key names, paths, and consumer behavior for analysis.
   Keep values and secrets out of summaries. Confirm whether the change applies
   to TSTS; an APIM reference in code is a lead, not proof of an APIM platform
   change. For an unversioned APIM change, obtain scoped remote evidence or
   return `UNVERIFIED`.
3. Resolve the matching TSTS source from the repository's own `.env.tsts` or
   the current `configuration-tsts-k8s` repository by service identity and key,
   not by filename similarity alone. Compare the relevant key and immediate
   consumer with the changed environment. Keep TSTS-specific hosts, IDs,
   credentials, and feature settings distinct; never copy QA values blindly.
4. Record one result per changed configuration contract:
   `NO_TSTS_IMPACT`, `TSTS_ALREADY_ALIGNED`, `TSTS_CHANGE_REQUIRED`, or
   `UNVERIFIED`. Include the changed source/key, TSTS counterpart or missing
   evidence, and the next owner action. A missing counterpart is `UNVERIFIED`,
   not automatic permission to create a manifest.
5. If a TSTS change is required, include it only when that exact repository and
   DevOps-owned scope are authorized. Otherwise report the dependency to DevOps.
   Validate the changed producer/key, consumer, and intended TSTS behavior
   separately from any claim about deployment or runtime health.

## One-time historical review

For a backlog request, first choose the service list and baseline/date or MR
range. Process one service and its TSTS counterpart at a time with the same
incremental check, deduplicate repeated keys, and produce a bounded list of
confirmed corrections and unknowns. Reconcile that list with the responsible
owners before proposing edits. Prefer this one-time review before considering
a schedule; a daily full-environment diff would repeatedly surface intentional
environment differences and would not prove runtime failure.
