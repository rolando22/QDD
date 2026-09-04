# QDD Sky memory — beta

Status: inactive comparison variant. This file is packaged but not materialized
into workspace memory by default.

This QDD-managed file adds reusable operational knowledge to the workspace
memory. Strict workflow and capability contracts remain authoritative. Recheck
mutable facts in current code, configuration, remote refs, deployed artifacts,
or runtime evidence.

Workspace-specific and user-authored memories live in separate files beside
this one. QDD installation and updates refresh only the active managed file.

## Business boundaries

### Confirm the scope and evaluation model of every feature flag

Do not assume that enabling or disabling a flag affects the complete flow.
Locate the exact key, getter, consumer, fallback/default, and evaluation model.
Name whether it controls intake, processing, notification, UI, an experiment,
an operational kill switch, or another boundary. Check separately:

- records already accepted before the flag changed;
- a newly opened client versus an already open client;
- dynamic refresh versus restart/reload behavior;
- backend continuation while a frontend signal is hidden.

Confirm whether the flag is evaluated dynamically or only at startup, whether
it requires restart or reload, and how it affects existing in-flight state.

### Derive the effective SLA for age-based scheduled processing

When records become eligible after an age threshold and a scheduler processes
them periodically, calculate the earliest and worst-case processing times from
the threshold, scheduler cadence, execution time, and retries. Do not treat the
eligibility threshold as the effective SLA. This rule does not apply to
immediate or event-driven processing.

### Define recovery for asynchronous states that can survive a transient failure

For every persisted intermediate or failed state, decide whether it is
retryable, terminal, or manually recoverable. When retry is allowed, define its
idempotency or deduplication key, backoff, attempt limit, observability, and
owner. A scheduler proves recovery only when it explicitly selects and safely
processes that state.

### Use one effective authority for a business value that must stay consistent across boundaries

When multiple components must agree on the same business value, define its
authoritative source and propagate that value through the contract. Derive
consumer-specific representations only when their rule is explicit and tested.
Do not independently recalculate the same semantic value in several services.
This does not require one global source for values that are intentionally
context-specific.

### Preserve the intended meaning when time crosses system boundaries

When a timestamp represents an instant, calculate and persist it independently
of presentation timezone. Apply the provider-required timezone and string
format only at the boundary. When the business rule is calendar-local instead,
name that timezone explicitly. Test daylight-saving transitions and date
rollovers when they can affect the result; add threshold and already-expired
cases only when the flow uses those rules.

### Protect terminal state against concurrent writers

When more than one actor can update the same record, enforce terminal-state
preconditions atomically at the write boundary, using a conditional update,
compare-and-set, or transaction. A prior read or check is insufficient. Expiry,
retry, or pending transitions must not overwrite paid, fulfilled, completed,
cancelled, or otherwise final state. Test competing transitions and verify both
the preserved state and the absence of prohibited downstream effects.

### Select collection elements by business meaning, not raw position

When an ordered collection represents a business structure, define the semantic
element the consumer needs before selecting an index. For itineraries,
distinguish the first segment, the final segment of the outbound leg, and the
final segment of the complete journey. Do not replace `first` with global
`last` without verifying grouping and ordering. Test direct, connecting,
round-trip, and incomplete structures when those variants are supported.

### Do not use mutable presentation URLs as business identity

When a URL can acquire tracking, locale, host, path, or optional query changes,
do not use the raw browser-visible value as an exact persistence key. Prefer a
stable domain identifier. When a legacy contract requires URL lookup, define
the same canonicalization for writes and reads, preserve only components that
belong to identity, and percent-encode the URL when transporting it inside
another URL. Test additional, reordered, and encoded query parameters.

### Include every result-changing input in the cache contract

If a request parameter changes the returned data, include it in the cache key
or cache the shared response before applying that parameter. Otherwise,
different requests can incorrectly receive the same cached result.

## Investigation

- Carry one business identifier and one bounded time window across an async
  chain. Join separately summarized datasets by the strongest shared identifier
  before publishing counts or percentages.
- Never extrapolate a retained sample to the unobserved population. State the
  sample selection and the missing denominator.
- Classify business guards and idempotency outcomes separately from transport,
  provider, application, parsing, and unknown failures. A generic error log is
  not a root-cause category.
- A code-only risk is not an observed incident. Keep potential defects separate
  from behavior demonstrated in the named environment and candidate.
- Health requires forward progress at the relevant boundary. A quiet log window
  or absence of unusual errors does not prove that queued, pending, or external
  work advanced.
- When a privileged evidence path is unavailable, use an authorized read-only
  surface and retain the inaccessible hop as missing evidence.

## Testing and measurement

- A convenient mock can hide a module-format, transpilation, serialization, or
  provider-shape mismatch. When that shape matters, inspect emitted code or run
  a faithful boundary with the real runtime representation.
- Reconcile repository scripts with CI configuration before first publication.
  Package-level thresholds, test selection, runtime version, and CI gates may
  differ even when the same command name is used locally.
- Measure performance or token cost from repeated observed runs, not static
  prompt size or one sample. Record sample count, model/effort, cache state,
  measurement method, duration, retries, success, and variance. Cumulative
  telemetry events are snapshots unless their schema explicitly says otherwise.

## Durable artifacts

- Write a durable document as the final definition of the system or decision.
  State what exists, how it behaves, who owns it, what validates it, and its
  current limits. Do not narrate drafting, discarded alternatives, cleanup, or
  how the document evolved unless that history is operationally necessary or
  explicitly requested.
- A diagram must communicate the requested relationship when rendered. Syntax
  validity alone does not prove hierarchy, flow, ownership, or viewport quality.
- Keep long-lived architecture or business-flow facts in the packaged knowledge
  source. Memory links to that owner instead of maintaining a second copy.
