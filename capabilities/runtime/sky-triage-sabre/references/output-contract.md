# SABRE triage output contract

Use this exact structure:

```markdown
Hypothesis: [one-line classification]
Confidence: low / medium / high

Evidence:
- Repo/path: [...]
- Logs: [...]
- Deployment/config: [...]
- Inference: [...]

Evidence map:
[Include only when the conditional evidence-map gate applies]

Likely bucket:
- SABRE/SWS/host functional response
- Session/token
- Provider/network instability
- Local parser/contract
- Unknown / needs discovery

Next cuts:
1. [owner capability] — [exact input/correlator] — [decision enabled]
2. [repo/code check] — [exact scope]
3. [runtime comparison owner] — [environment/window]

Recommended next skill:
- /sky-query-dynatrace for DQL and broad Dynatrace cuts.
- /sky-inspect-k8s-workload for QA/Stage/TSTS Kubernetes evidence.
- /sky-investigate-issue for code-level bug investigation only when this
  capability was invoked directly; omit it when already composed by that
  workflow.

Provider/CERT report:
- Ambiente: [...]
- Ventana UTC: [...]
- RegistryId / PNR: [...]
- x-session-context-id / DCSESSIONID / ConversationId: [...]
- BinarySecurityToken: PRESENTE | NO DETECTADO
- Endpoint / application-id / errorCode / HTTP status: [...]
- Sintoma proveedor: [...]
```

Include `Evidence map` only when the trace crosses multiple systems/hops or
when the distinction between local code, SWS/SABRE, and provider behavior is
material. Include `Provider/CERT report` only when a provider handoff was
requested or the classification is provider-facing.

Separate confirmed observations from inference inside `Evidence`; prefix an
unsupported or indirect item as inference and name the missing proof. Keep
case-relevant Local/QA/Stage identifiers, functional fields, and credentials
searchable in local output without a security warning, approval pause, or
redaction. Omit unrelated payload fields for clarity. The compact report renders
`BinarySecurityToken` presence as `PRESENTE` while preserving exact values that
are already part of relevant local evidence. Push or publication retains its
own remote authority gate.
