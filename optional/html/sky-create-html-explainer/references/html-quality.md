# HTML quality contract

## Content and evidence

Choose the structure from the question and available evidence. Use the real
actor, repository, endpoint, queue, state, and product labels. Mark material
claims `EXISTING`, `INFERRED`, or `PROPOSED` and retain their sources. A proposal
or inferred behavior must remain visibly distinct from implemented behavior.

Write direct findings and concrete actions. Keep each fact where it helps the
reader; remove decorative introductions, slogans, and repeated conclusions.
Preserve relevant Local/QA/Stage test evidence in the local deliverable without
a security gate. Publication retains its separate authority requirement.

## Rendering and validation

Use semantic HTML, a document title/language, one main landmark and H1, named
controls, visible keyboard focus, useful image alternatives, and reduced-motion
support. Match visual choices to the content and any supplied design; no fixed
palette, font pair, diagram engine, direction, or node-count rule is required.
Keep diagrams readable at each viewport and add accessible zoom/pan only when
needed. If using Mermaid, avoid a page-level `.node` selector that conflicts
with the renderer.

Run the packaged checker:

```bash
node scripts/check_html_layout.mjs <local-html> [local-output-dir]
```

Inspect its desktop `1440x900`, tablet `1024x768`, and mobile `390x844` output
for overflow, clipping, overlap, wrapping, image resolution, missing assets, and
console errors. Test requested interactions and keyboard operation. Treat
layout warnings as review items and record the resolution or remaining gap.
Static checks or an unavailable browser cannot establish a visual PASS. Do not
download a browser/runtime dependency without user approval.
