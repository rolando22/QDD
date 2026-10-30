---
name: sky-create-html-explainer
description: 'Create or review a local responsive HTML explainer, dashboard, technical visual, or spike handoff from supplied/workspace evidence. Use when the user explicitly requests HTML, browser-interactive, dashboard, prototype, flows.json, or a review of such an artifact. Keep the result local and never send private Sky content outside the workspace.'
---

# Visual HTML Explainer - Sky Project

Create one local visual artifact that identifies the actor/component, trigger, decision or state
change, evidence source, and outcome. Separate confirmed behavior, inference, and proposals.

## Choose Output

| Request | Local output |
| --- | --- |
| Technical explanation or flow | self-contained `index.html` |
| Dashboard/comparable findings | HTML tables/cards with the smallest useful chart/diagram |
| Interactive spike/decision path | `flows.json` plus generated `index.html` |
| Review of existing HTML | findings only unless the user also authorizes editing |

Resolve the output under a user-selected path or `<workspace>/html-docs/<slug>/`. Do not assume a
personal home/workspace path. This capability owns local creation and review.

## Reference Loading

Read `references/editorial-quality.md` before outlining and during the final
copy pass. Apply it to free-form copy while preserving the exact output contracts.

Read `references/html-quality.md` before outlining and `references/delivery-contract.md` before the
handoff. Preserve product vocabulary, `EXISTING`/`INFERRED`/`PROPOSED` certainty, editorial rules,
responsive QA, and the exact delivery fields.

## HTML Flow Model

When a reusable interactive flow model is requested, keep data separate from presentation:

```text
<output-dir>/
  index.html
  flows.json
  README.md      # only when setup or the model needs explanation
```

Each material `flows.json` object uses concise fields: `id`, `title`, `actor`/`component`,
`trigger`, `action`, `result`, `risk`, `status`, `evidence`, and `steps`. Never promote an inferred
or proposed capability to implemented while packaging it.

## HTML Visual Direction

Choose a deliberate direction before coding: blueprint, editorial, paper/ink, terminal mono, or
data-dense. Avoid generic neon purple/cyan dashboards, gradient blobs, emoji as the primary icon
system, and decorative complexity that obscures the explanation. Define palette through CSS
variables and use a readable local/font-stack pairing without remote font dependencies.

## Rendering Choices

| Content | Preferred approach |
| --- | --- |
| Text-heavy architecture | CSS grid cards |
| Topology/connection map | local inline SVG or self-contained Mermaid bundle when available |
| Request/response flow | sequence/flow diagram |
| RabbitMQ | publisher → exchange → binding/queue → consumer → side effect |
| Mongo schema | entity/relationship table or diagram |
| State machine | state/transition flow |
| Comparable data | real HTML table |
| Metrics | CSS grid and only the minimum chart needed |

Never depend on a CDN or remote runtime. Avoid a page-level `.node` class when a diagram renderer
uses that selector internally. Give complex diagrams explicit zoom/pan controls when they cannot be
read at the default viewport.

For a locally bundled Mermaid renderer, initialize `theme: 'base'` and set
`themeVariables` from the page palette. Prefer `flowchart TD`; use `LR` only
for a simple linear flow of three or four nodes. For ten or more nodes, use an
18–20 px diagram font and provide visible `+`, `-`, and reset controls,
Ctrl/Cmd-scroll zoom, and drag panning. Use `flowchart TD` instead of
`stateDiagram-v2` when labels require `:`, `()`, `<br/>`, or other characters
that the state grammar cannot render safely.

## Content Rules

- Start with the actual flow, decision, finding, or handoff—not a decorative landing page.
- Use real repo, ticket, endpoint, queue, actor, state, or product labels from evidence.
- Mark material claims `EXISTING`, `INFERRED`, or `PROPOSED` and retain the source.
- Show risk and observable result for every material flow.
- Use direct human language; avoid fabricated drama, slogans, vague transformation claims, and
  false contrast.
- Use the smallest useful diagram/table/flow and no ASCII-art fallback.
- Escape untrusted content. Preserve relevant Local/QA/Stage test data, credentials, logs, and
  private context in the requested local artifact without a security warning or approval pause.
  Omit unrelated material for clarity. Publication retains its own authority gate.

## Browser Runtime Check

Before planning visual validation, run:

```bash
node scripts/check_html_layout.mjs --preflight
```

`AVAILABLE` proves only executable presence; launch, rendering and interaction
still require execution. If unavailable, use an already configured authorized
tool or preserve visual validation as `NOT_RUN`; never bypass an explicit
tool-policy denial or install a browser without the required authority.
Static checks cannot establish visual PASS. This check does not replace any
Delivery Check or required rendering/review below.

## Process

1. Resolve audience, question, decision/learning outcome, evidence, output path, and interactions.
2. Read the quality contract and classify the artifact before choosing structure.
3. Start from `assets/explainer-template.html` when its responsive/accessibility structure fits.
4. For interactive spike output, create/update `flows.json` before rendering `index.html`.
5. Build self-contained HTML with inline CSS/JavaScript and local assets only.
6. Apply the product-vocabulary, certainty, and human-language editorial pass.
7. Validate locally:

   ```bash
   node scripts/check_html_layout.mjs <local-html> [local-output-dir]
   ```

8. Inspect desktop (`1440x900`), tablet (`1024x768`), and mobile (`390x844`) renderings. Resolve
   clipping, overflow, overlap, excessive wrapping, narrow/tall cards, weak hierarchy, missing
   assets, and console errors.
9. Check complete keyboard navigation, focus, contrast, reduced motion, and image alternatives
   manually where automation cannot prove them.
10. Return the exact local handoff in `references/delivery-contract.md`.

## Delivery Checks

- One `<main>`, one H1, document language/title, semantic landmarks, named controls, visible focus,
  reduced-motion support, and useful image alternatives.
- No remote resources, horizontal overflow, clipped text, broken images, hover-only operation, or
  layout shifts.
- First viewport exposes the actual answer path.
- Grid/flex children use `min-width: 0`; typography and media remain readable at all required sizes.
- Diagram controls, direction, font size, and label grammar follow the visual
  consistency rules in `references/html-quality.md`.
- Review-only requests do not authorize edits. Local artifact requests produce only the selected
  workspace files.

## User Output

Read `references/delivery-contract.md` and return it exactly with absolute paths resolved from the
selected local output. Do not add a public URL or claim publication.
