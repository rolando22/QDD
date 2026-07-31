# SABRE discovery tasks

This file is the initial deterministic discovery queue. Running
`python3 -B scripts/sabre_agent.py discover --workspace <workspace>` writes the
runtime copy under `<workspace>/.sky-ai/work/sky-triage-sabre/` from current
local evidence; add `--remote --gitlab-group <group/subgroup>` only when remote
discovery is explicitly requested and authorized.

- [ ] P0: inspect direct host/SWS integrations and their current runtime error signatures.
- [ ] P1: resolve missing local repositories and producer/consumer boundaries.
- [ ] P2: classify retry, token, functional-provider, and transport families with current evidence.
- [ ] P3: promote sanitized candidate catalog entries only after runtime confirmation.
