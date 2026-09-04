# QDD Sky memory

This QDD-managed file adds reusable operational knowledge to the workspace
memory. Strict workflow and capability contracts remain authoritative. Recheck
mutable facts in current code, configuration, remote refs, deployed artifacts,
or runtime evidence.

Workspace-specific and user-authored memories live in separate files beside
this one. QDD installation and updates refresh only this managed file.

## Business boundaries

### Verify what a feature flag actually controls

Trace its exact key, default, consumer, and evaluation timing. Distinguish
intake, processing, notification, UI, and kill-switch controls; one flag may not
stop the complete flow. Check existing in-flight records and whether the change
requires a restart or reload.

### Calculate the effective SLA of scheduled processing

When eligibility depends on age and work runs periodically, include the
threshold, up to one scheduler cadence, execution, and retries. Do not equate
the eligibility threshold with the SLA. This does not apply to immediate or
event-driven processing.

### Classify recovery for persisted asynchronous failures

Mark each intermediate or failed state as retryable, terminal, or manually
recoverable. For retries, define idempotency or deduplication, backoff, attempt
limit, and observability. A scheduler recovers only states it explicitly selects.

### Keep one authority for shared business values

When components must agree on a value, define its source and propagate it.
Recalculate it only through an explicit, tested derivation. Values that are
intentionally context-specific may have different authorities.

### Preserve time semantics across boundaries

For an instant, calculate and store it independently of presentation timezone;
format it at the provider or UI boundary. For a calendar-local rule, name its
timezone. Test daylight-saving and date rollover only when they can affect it.

### Protect terminal state from concurrent writes

When actors can update the same record, guard terminal-state preconditions
atomically at the write boundary; an earlier read is insufficient. Nonterminal
transitions must not overwrite final states. Test competing transitions and
prohibited downstream effects.

### Select collection elements by business meaning

Define the required semantic element before using `first` or `last`. For an
itinerary, the first segment, outbound destination, and complete-journey endpoint
are different; a global `last` is wrong for some round trips. Test the supported
structures.

### Model user-visible states explicitly

When asynchronous data drives a screen, keep idle, loading, results, empty, and
error distinct. Request completion does not imply a successful empty result;
otherwise failures or overlapping requests can render a false empty state.

### Do not use mutable presentation URLs as business identity

If a URL can gain tracking, locale, or optional query changes, prefer a stable
identifier. If URL lookup is required, canonicalize writes and reads identically
and encode the URL when transporting it inside another URL. Test extra and
reordered parameters.

### Include every result-changing input in the cache contract

If a request parameter changes the returned data, include it in the cache key
or cache the shared response before applying that parameter. Otherwise,
different requests can incorrectly receive the same cached result.

### Verify runtime use before deprecating a component

A sparse or empty repository does not prove the deployed component is unused.
Before removal, verify the effective image and configuration, current callers
or ingress, observed traffic, and downstream consumers in the target
environment.

## Investigation

### Correlate before aggregating

Use the same time window and strongest shared identifier. Report percentages
only for the matched population, state the sample and denominator, and never
extrapolate retained subsets or mix service-wide aggregates.

### Classify outcomes before counting failures

Separate business guards and idempotency from transport, provider, application,
parsing, and unknown failures. A generic error label does not establish root
cause. At integration boundaries, preserve a stable provider code or safe
category and a correlation identifier before wrapping an error; otherwise
distinct causes become indistinguishable.

### Prove progress at the expected boundary

Quiet logs or no unusual errors do not show that queued, pending, or external
work advanced.

### Verify external state after changing its declaration

Changing a workflow, manifest, decorator, or application configuration proves
only the declared intent. After deployment, verify the external state it should
reconcile; existing platform policy, import maps, or broker bindings may remain
unchanged.

### Preserve unavailable evidence as a gap

If a required evidence path is unavailable, use an authorized read-only
alternative and keep the inaccessible hop as missing evidence.

## Testing and measurement

### Keep mocks faithful to runtime shape

When module, serialization, or provider shape affects behavior, inspect emitted
code or exercise the real boundary; a convenient mock can make a broken runtime
pass.

### Measure cost or performance from repeated runs

Use repeated observed runs, not static size or one sample. Report sample count,
measurement setup, cache state, success rate, and variance; do not sum
cumulative telemetry snapshots.

## Durable artifacts

### Write durable documents as the final definition

State current behavior, ownership, validation, and limits. Exclude drafting
history and discarded alternatives unless operationally necessary or requested.
