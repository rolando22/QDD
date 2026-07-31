---
name: sky-verify-deployment
description: 'Read-only verification that the expected repository artifacts are actually deployed in QA, TSTS, Stage, or another named environment. Use when the user asks what version is deployed or before functional verification. Do not run acceptance tests, diagnose behavior, restart workloads, or claim QA passed.'
---

# Verify Deployment

## Contract

Compare declared candidate identity with current runtime identity. This is deployment evidence, not
functional evidence.

## Reference Loading

Before querying runtime state, read
`references/deployment-result-contract.md` completely. Use its exact headings, per-repository table,
identity fields, section order, and verdict aggregation rules. Do not return a prose-only verdict
or collapse an unverified participating artifact.

## Inputs

- environment;
- every participating repository/service;
- expected SHA, tag, image, or immutable digest;
- relevant deployment/namespace when known.

Use current runtime and remote evidence. Do not trust remembered pods, tags, or prior screenshots.

## Checks

1. Load `SKY_K8S_ALLOWED_ENVIRONMENTS` and the matching
   `SKY_K8S_<ENV>_CONTEXTS` mapping from runtime configuration or
   `<workspace>/.sky-ai/qdd.env`.
2. Use a read-only Kubernetes MCP for workload identity. Record its concrete
   limitation before using `kubectl`.
3. If Kubernetes cannot execute because GCloud/VPN or its read path is
   unavailable, compose `sky-query-dynatrace` only when Dynatrace exposes an
   explicit immutable SHA, tag, image or digest tied to the exact workload and
   current window. Service name, traffic or observed behavior alone never prove
   deployment identity.
4. Resolve the workload without assuming namespace equals service.
5. Read deployment/pod image and immutable identity when available.
6. Compare each runtime artifact with the expected repository candidate.
7. Record readiness/health only as deployment corroboration.
8. For multi-repo changes, require a result for every participating service.

## Verdict

- `DEPLOYED_MATCH`;
- `DEPLOYED_MISMATCH`;
- `UNVERIFIED`.

Return the loaded deployment-result contract with one row for every participating repository,
current timestamp/window, exact environment, immutable expected/observed identities, mismatches,
confirmed facts, inference, missing proof, and readiness only as corroboration. Never emit
PASS/FAIL for business behavior.
