---
name: sky-inspect-k8s-workload
description: 'Read-only Kubernetes log diagnostics for QA/Stage/TSTS by entity (PNR, registryId, bookingId) or failing pods. Use when the user asks for "buscá logs", "PNR no llegó", k8s errors, or cross-service runtime traces.'
---

# Inspect Kubernetes Workload

## Invocation Metadata

- Argument hint: `<namespace/workload | correlator> [QA|STAGE|TSTS]`

## Reference Loading

Read `references/read-recipes.md` and `references/diagnostic-output-contract.md` completely
before querying or reporting. Then load the data-authority standard from the first path that
exists: `../../../docs/standards/data-authority.md` in the source tree or
`../_qdd-docs/standards/data-authority.md` in a flat installation. Preserve the exact diagnostic headings, representative
line, probable-cause certainty, and next-step boundary.

## Portable Context Resolution

Load allowed environments and context mappings from runtime configuration or
`<workspace>/.sky-ai/qdd.env`. The canonical Sky context names below are stable defaults only
when they are present in the current kubeconfig. Never infer a context from an environment label,
never use Prod, and never mutate workloads. Prefer a read-only Kubernetes integration; use
`kubectl` only when the integration cannot satisfy the read and record that limitation.


Skill for finding where a flow breaks in QA/Stage by tracing an entity (PNR, registryId, bookingId, etc.) across multiple services, or detecting crashed pods/consumers with no messages.

**Permissions**: READ-ONLY — `kubectl get`, `kubectl logs`, `kubectl describe`.
Write commands (delete pod, rollout restart, etc.) are written out for the dev to execute from their terminal.

---

## QA/STAGE evidence boundary

Own only Kubernetes workload identity, health, events and logs. Accept a
frontend result, persistence observation, entity and correlation time from the
calling workflow when they already exist, but do not execute a frontend case,
query MongoDB, assess evidence sufficiency, or decide Jira publication here.

Trace the supplied correlator through Kubernetes logs and return the runtime
observation with its environment and timestamp. `sky-run-tests` owns functional
execution and the local case record; `sky-assess-qa-evidence` owns the evidence
verdict; `sky-publish-qa-evidence` owns any approved Jira write. A missing
non-Kubernetes surface is reported to the caller and does not expand this
capability into that owner's operation.

Preserve case-relevant data from confirmed QA/Stage logs intact, including
business identifiers, synthetic identity/contact fields, amounts, test-only
credentials, and relevant payload fields. Do not censor or downgrade the
runtime evidence from field shape alone. If a Prod/real-customer contradiction
appears, preserve it in the local result and report the environment failure.
Omit unrelated records for clarity.

If GCloud authentication blocks `kubectl`, use an already available read-only
integration or retry one scoped read after reauthentication is available. If
Kubernetes remains unavailable, return the precise access blocker and preserve
any caller-supplied correlators. The calling workflow may use
`sky-query-grafana` for application logs; Grafana cannot fill Kubernetes-only
status, restart, event, or image fields. Do not claim a Kubernetes result from it.

---

## Available contexts

| Alias | Context source |
|-------|----------------|
| `qa` *(default)* | current `SKY_K8S_QA_CONTEXTS` mapping |
| `stage` | current `SKY_K8S_STAGE_CONTEXTS` mapping |
| `tsts` | current `SKY_K8S_TSTS_CONTEXTS` mapping |
| `web-qa` | QA mapping entry for the web cluster |
| `web-stage` | Stage mapping entry for the web cluster |

Resolve namespace and deployment from current workload/config evidence. Never assume namespace
equals service name.

**⚠️ Deployed version ≠ tag name**: a tag `v1.13.0` without suffixes can perfectly be the last deployed in Stage or Prod. NEVER assume the tag must contain "stage" or "prod" in the name. To correlate code with what is deployed: read the pod image with `kubectl describe pod <pod> -n <ns> --context <ctx> | grep Image:` and compare with the CI/CD pipeline. The tag name is just semantics — what determines the deploy is the pipeline.

---

## Mode 1 — Trace an entity through the flow

**When to use**: the dev says "registryId X is not arriving", "PNR Y is not processing", "order Z got lost".

### Step 1 — Map involved services

Before searching logs, reason about which services participate in the data's flow:
- Use `sky-consult-knowledge-source` to resolve the packaged relative `ARCHITECTURE.md` first, then
  verify contract-critical claims against current code/configuration.
- Ask only when the service path cannot be resolved from the knowledge source,
  current code/configuration, and supplied correlator.

Example for a `registryId`:
```
initial-sale-registry-management → (RabbitMQ) → fulfillment-ms → (RabbitMQ) → ...
```

### Step 2 — Check status of relevant pods

```bash
# For each service in the flow
kubectl get pods -n <service> --context <context>
```

Immediately identify:
- `CrashLoopBackOff` / `OOMKilled` → crashed pod, this is the cut-off point
- Recent `RESTARTS > 0` → instability, also review logs from the previous container
- `0/1 Running` → pod not ready, consumer is probably not consuming
- All replicas in `Running` with `0` restarts → normal health, keep searching in logs

### Step 3 — Fetch logs per service and save to /tmp

For each service in the flow, use the **deployment name** (more stable than pod name, which changes with each restart):

```bash
# Always prefer deployment name — k8s picks the right pod automatically
kubectl logs -n <namespace> deployment/<deployment-name> \
  --context <context> \
  --since=2h \
  --tail=3000 \
  > /tmp/logs-<namespace>.txt 2>/dev/null

# If you need the previous container (pod with restarts):
kubectl logs -n <namespace> deployment/<deployment-name> --previous \
  --context <context> --tail=200 \
  > /tmp/logs-<namespace>-prev.txt 2>/dev/null
```

The deployment name is obtained from Step 2: `kubectl get pods -n <namespace>` shows the pod prefix — the deployment has the same base name without the random hash (e.g. pod `fulfillment-ms-abc123-xyz` → deployment `fulfillment-ms`).

- Start with `--since=2h`. If the entity doesn't appear, expand to `--since=6h`.
- If there are multiple deployments in the namespace, repeat for each one and save with a different suffix.

### Step 4 — Search the entity

Use `rg` against the bounded local log file:

```
rg -n -C 3 '<PNR|registryId|bookingId>' /tmp/logs-<service>.txt
```

Repeat for each service in the flow. This builds a map of where it arrived and where it didn't.

### Step 5 — Trace analysis

With Grep results, build the timeline:

```
✅ initial-sale-registry-management  → appeared at 14:23:01 (PUBLISHED)
✅ fulfillment-ms                     → appeared at 14:23:03 (RECEIVED)
❌ notification-ms                    → NOT found in logs from the last 2h
   └─ Pod status: 0/1 Running (consumer not consuming)
```

**Diagnostic signals:**

| Situation | Likely diagnosis |
|-----------|-----------------|
| Entity reaches publisher but not subscriber | Consumer down or RabbitMQ binding broken |
| Entity reaches subscriber but generates error | Bug in the consumer handler |
| Entity doesn't appear in any service | Never published — problem is upstream |
| Entity appears with DB error | MongoDB/gateway down |
| Entity appears repeatedly with error | Retry storm — DLQ or error handler is problematic |

---

## Mode 2 — Detect general errors in a service

**When to use**: the dev says "something is weird in booking-management", "the pod is failing".

### Step 1 — Pod status

```bash
kubectl get pods -n <service> --context <context>
```

If there is `CrashLoopBackOff` or high restarts:
```bash
kubectl describe pod <pod> -n <service> --context <context>
# Read the "Events" section at the end — that's where the crash cause is
```

### Step 2 — Save logs to /tmp

```bash
# Recent logs
kubectl logs -n <service> <pod> --context <context> --since=30m --tail=1000 \
  > /tmp/logs-<service>.txt 2>/dev/null

# If there were restarts, also the previous container
kubectl logs -n <service> <pod> --context <context> --previous --tail=200 \
  > /tmp/logs-<service>-prev.txt 2>/dev/null
```

### Step 3 — Search errors

```
rg -n -i -C 2 'error|exception|fatal|ECONNREFUSED|ETIMEDOUT|Cannot read|TypeError' \
  /tmp/logs-<service>.txt
```

If there are too many results (noise), refine:
```
rg -n -C 3 '\\[31m|\\bERROR\\b|\\bFATAL\\b|UnhandledPromise|MongoError' \
  /tmp/logs-<service>.txt
```

### Step 4 — Analysis and report

Group errors of the same type while ignoring timestamps and variable hashes. Report only with the
exact structure in `references/diagnostic-output-contract.md`; do not maintain a second inline
format.

---

## Read-only handoff — write commands for the operator

**NEVER execute these commands in this capability.** When diagnosis supports a mutation, include
the exact command only as a `Next steps` item, label it
`OPERATOR_ACTION_REQUIRES_APPROVAL`, and leave
execution to a separately authorized operator workflow:

```
To restart the pod (if diagnosis indicates stuck pod):

  kubectl delete pod <pod-name> -n <namespace> \
    --context <resolved-context>

  (this deletes the pod and k8s recreates it automatically)
```

```
To watch logs in real time while running the test:

  kubectl logs -n <namespace> <pod> \
    --context <resolved-context> \
    -f --since=1m
```

```
To check a deployment status:

  kubectl describe deployment <deployment-name> -n <namespace> \
    --context <resolved-context>
```

---

## Token strategy — efficiency rules

- **Always save to /tmp before analyzing** — don't process kubectl stdout directly
- **Use `rg`, not unbounded log reading** — search for the exact entity/error family first.
- **Time window proportional to the problem**: bug reported now → `--since=30m`; "don't know when it happened" → `--since=2h`; historical investigation → `--since=6h`
- **Conservative tail**: 1000-3000 lines max per pod. If you need more, it's a sign the filter is too broad
- **Don't read logs from unrelated services** — map the flow first, read only the relevant ones
- **One precise Grep is worth more than reading 500 lines** — always search for the specific entity before searching for generic errors

---

## Invocation examples

```
/sky-inspect-k8s-workload                                    → general service status for current service
/sky-inspect-k8s-workload booking-management                 → errors in booking-management, QA
/sky-inspect-k8s-workload booking-management stage           → same in Stage
"buscá el registryId ABC-123 en qa"          → traces the ID across all services in the flow
"el PNR XYZ no llegó a fulfillment"          → traces from publisher to where it gets lost
"consumer de reservation-order no consume"   → verifies pod + RabbitMQ binding + logs
```
