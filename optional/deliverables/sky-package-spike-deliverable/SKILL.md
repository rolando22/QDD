---
name: sky-package-spike-deliverable
description: 'Package an already completed Sky spike or research result as an interactive standalone HTML, executive DOCX or Markdown, flows.json model, or reviewable handoff bundle. Use only when the user explicitly asks to package existing findings; do not perform or invent the missing research.'
---

# Sky Package Spike Deliverable

Create reviewable artifacts from completed technical research. The first screen shows the actual
flow, decision table, findings, or handoff—not a decorative landing page.

## Boundary

- This capability packages supplied or workspace-backed findings. It does not claim that missing
  investigation was performed.
- Produce only the explicitly selected local artifacts and preserve their evidence boundary.
- Select formats from the user's requested result, such as "un HTML" or "una presentación";
  never require a skill name. Without a format request, create a concise Markdown handoff.
- HTML and presentation generators are optional on-demand support. A document or JSON handoff
  does not require, load, or install either generator. Use an already installed matching capability
  only for its requested format; otherwise use available local authoring/rendering tools. Missing
  optional support does not block a different selected format or authorize installing extensions.
- Preserve relevant Local/QA/Stage test data, credentials, and logs in the selected local artifact
  without a security warning or extra approval; publication retains its separate authority gate.
- A request for a technical specification from requirements is not a completed-spike packaging
  request.

## Choose Output

| User need | Output |
|---|---|
| Interactive explanation, flow, or decision path | `flows.json` plus standalone `index.html` |
| Business/executive handoff | DOCX or concise Markdown, according to the request |
| Structured source of truth for later rendering | `flows.json` |
| Reviewable bundle | requested artifacts plus a minimal README when setup needs explanation |
| Presentation | package the evidence brief, then use the explicit presentation capability |

Resolve output under a user-selected directory or `<workspace>/output/<slug>/`. Never assume a
personal home, owner, repository, or remote destination.

## Reference Loading

Read `references/editorial-quality.md` before outlining and during the final
copy pass. Apply it to free-form copy while preserving the exact output contracts.

- Read `references/flow-json-schema.md` before creating or changing `flows.json`.
- Read `references/docx-response-outline.md` for a formal document.
- Read `references/delivery-contract.md` before the handoff.

## Process

1. Extract the core question, audience, decision, completed findings, evidence, and missing evidence.
2. Choose the minimum requested output. Do not generate every format by default.
3. Preserve every material flow, capability, result, and recommendation as `EXISTING`, `INFERRED`,
   or `PROPOSED`, with its concrete source, risk, and expected result. Use real product labels.
4. For interactive HTML, create or refresh `flows.json` first and validate the schema.
5. Only for requested interactive HTML, use the packaged standalone renderer:

   ```bash
   python3 scripts/build_flow_html.py <flows.json> <index.html>
   ```

6. For DOCX, use the available document-authoring runtime and the exact outline. Reuse
   `flows[].summary`, `expectedBusinessResult`, `risk`, certainty, and evidence; do not copy long
   code blocks.
7. Apply a human-language editorial pass: direct findings, concrete actions/evidence, real product
   vocabulary, and no artificial drama or unsupported transformation claims.
8. Validate the selected artifacts locally. HTML must require no fetch, CDN, server, secret, or
   private absolute path. For selected HTML, render and inspect desktop, tablet, and mobile with an
   available local browser. The optional HTML capability may supply its checker when installed;
   it is not a prerequisite for Markdown, JSON, or document output. Record unavailable visual
   validation explicitly rather than claiming PASS.
9. If the user requested a presentation, pass audience, type, decision, vocabulary, certainty,
   evidence, and CTA to the presentation capability. Do not claim a deck until it exists and was
   rendered. If that optional capability is absent, use the available presentation-authoring
   runtime without expanding into unrequested formats.
10. Return the exact delivery contract.

## HTML Rules

- Keep editable data (`flows.json`) separate from generated presentation (`index.html`).
- Start with the actual flows, decision, or findings.
- Show risk and expected result for every flow.
- Use labels from the inspected product/source and keep payloads concrete.
- Distinguish certainty states visually and textually.
- Avoid overlapping routes and unreadable connection diagrams; a clear ordered step list is valid
  when topology would be ambiguous.
- Keep HTML offline and self-contained. Preserve relevant Local/QA/Stage test data, credentials,
  logs, and provider URLs in the requested local deliverable without a security warning or approval
  pause. Omit unrelated material for clarity and remote dependencies for portability. Publication
  retains its own authority gate.
