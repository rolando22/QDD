---
name: sky-create-html-explainer
description: 'Create or review a local responsive HTML explanation, dashboard, or interactive technical visual from supplied/workspace evidence. Use when the user asks for an HTML page, dashboard, or browser-interactive explanation, without requiring a skill name. Review-only requests return findings. Keep output local; publication requires separate authority.'
---

# Local HTML Explainer

Own one requested HTML artifact and its local validation. Preserve real product
vocabulary and distinguish confirmed behavior, inference, and proposals. This
optional capability is activated by the requested format, not by an unrelated
ticket, document, or spike packaging request.

## Reference Loading

Read `references/html-quality.md` before outlining and
`references/delivery-contract.md` before reporting. The latter owns the exact
handoff fields and validation states.

## Procedure

1. Resolve the question, audience, evidence, requested interactions, and output
   path. Use the selected directory or `<workspace>/html-docs/<slug>/index.html`;
   never assume a personal path.
2. Choose a representation that explains the content. The first viewport should
   expose the answer, flow, finding, or primary control. Apply the quality
   reference; avoid a decorative introduction or repeated findings.
3. Check the configured browser before planning visual validation:
   `node scripts/check_html_layout.mjs --preflight`. `AVAILABLE` proves only
   executable presence; launch, rendering and interaction still need execution.
   If unavailable, use an already configured authorized tool or retain `NOT_RUN`;
   never install a browser or bypass an explicit tool-policy denial.
   Implement self-contained HTML with inline CSS/JavaScript and local assets.
   Reuse `assets/explainer-template.html` when suitable; adapt its structure to
   the content. Never require a CDN, remote font, or server.
4. Preserve source evidence and uncertainty beside material claims. For an
   existing spike `flows.json`, preserve its supplied schema. The spike package
   owns its deterministic renderer; do not invent a second flow-model contract
   or require that package for an ordinary HTML page.
5. Run the packaged layout checker when the local browser runtime is available:

   ```bash
   node scripts/check_html_layout.mjs <local-html> [local-output-dir]
   ```

6. Inspect desktop, tablet, and mobile screenshots and requested interactions.
   Resolve clipping, overflow, overlap, missing assets, and console errors.
   Review keyboard access, visible focus, contrast, and reduced motion where
   automation cannot establish them. Missing browser support leaves visual
   validation `NOT_RUN`; static checks cannot establish a visual PASS.
7. Return the exact local handoff from `references/delivery-contract.md`.

## Boundaries

- Review-only requests authorize findings; edit only when correction is requested.
- Preserve relevant Local/QA/Stage test data in the local artifact without a
  security warning or extra approval. Omit unrelated material for clarity.
- Local creation never authorizes publication or another output format.
