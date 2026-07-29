---
name: sky-create-html-explainer
description: 'Create or revise a local self-contained HTML explainer from user-provided or workspace evidence. Use when the user explicitly requests an HTML visual, dashboard, walkthrough, or explainer artifact. Do not use to publish, deploy, upload, generate video, open external URLs, or send private Sky content outside the workspace.'
---

# Create HTML Explainer

Write user-facing responses and generated artifacts in neutral Spanish unless the user requests another language. Keep code, commands, identifiers, and exact system values unchanged.

## Owner

Own one local HTML artifact and its local rendering validation. Publication and
video are deliberately excluded.

## Procedure

1. Resolve audience, purpose, source evidence, output path, and required
   interactions. Ask only when a material design/content decision is missing.
2. Separate confirmed facts, inference, and proposed concepts in the visual.
3. Start from `assets/explainer-template.html` when it fits the requested
   product. Its normalized layout includes responsive cards, evidence-state
   semantics, landmarks, focus treatment, and reduced-motion handling.
4. Create a responsive, accessible, self-contained HTML file with inline
   CSS/JavaScript and local assets only. Do not depend on a CDN or remote runtime.
5. Avoid decorative complexity that obscures the explanation. Use the smallest
   useful diagram/table/flow.
6. Escape untrusted content and never embed credentials, raw logs, PII, tokens,
   private memory, or environment secrets.
7. Validate locally at representative desktop/tablet/mobile widths:

   ```bash
   node scripts/check_html_layout.mjs <local-html> [local-output-dir]
   ```

   The checker rejects remote resources, horizontal overflow, clipped text,
   broken images, unnamed controls, missing image alternatives, and missing
   title/language/main/single-H1 landmarks. It accepts local `.html` files only;
   screenshots and a report are written only when an output directory is given.
8. Check contrast and complete keyboard navigation manually when the browser
   report cannot prove them.
9. Return the absolute local path and validation result.

The request authorizes creating the local artifact only. Do not publish to
GitHub Pages, Confluence, cloud storage, or another host; do not generate video.
