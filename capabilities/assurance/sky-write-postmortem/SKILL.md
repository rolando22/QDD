---
name: sky-write-postmortem
description: 'Draft or update one local blameless postmortem after an incident is resolved and evidence is sufficient. Use when timeline, impact, root cause, contributing factors, and prevention actions must be recorded. Never investigate an active incident, invent facts, publish externally, create tasks, or treat the draft as incident closure.'
---

# Postmortem - Post-Incident Review

## 1. Gather Context

Confirm the incident is resolved. Identify environment, impact, evidence sources, time zone,
start/detection/mitigation/resolution times, and affected services/users. Separate timestamped
evidence from operator recollection and mark missing evidence explicitly.

## 2. Build Timeline

Order observed events and interventions with one consistent time zone. Link each material event to
its source. Do not fill gaps with plausible but unproven activity.

## 3. Root Cause With 5 Whys

Separate symptom, immediate cause, root cause, and contributing factors. Use iterative "why"
analysis only while evidence supports the chain; do not force five invented answers.

## 4. Draft Format

Read `references/postmortem-output-contract.md` completely and use it as the only document format.
Preserve every canonical section and the action-item table. When evidence is absent, state the gap
inside the section instead of omitting it.

## 5. Confluence Publishing

This skill produces a local draft only. If the user explicitly requests publication, hand the final
approved document to `sky-publish-confluence-document`, show the exact target/payload preview, and
obtain the required external-write approval there. Do not publish or create Jira actions from this
skill.

## Blameless Rules

- Describe system conditions, decisions with available context, and missing safeguards; do not
  blame individuals.
- Distinguish confirmed facts, inference, and missing evidence.
- Record what worked and what did not work.
- Define proposed prevention/detection/mitigation actions with owner role, measurable completion
  criterion, and due date when known.
- Preserve confirmed QA/Stage test data when material. Omit secrets and real personal/Prod data by
  default; if the user explicitly requests an exact sensitive value in this exact local draft, warn
  once and honor that scope without inferring publication. Never call the draft incident closure.
