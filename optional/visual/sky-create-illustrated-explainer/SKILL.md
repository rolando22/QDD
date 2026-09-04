---
name: sky-create-illustrated-explainer
description: 'Create an explicitly requested illustrated Sky explanation using generated raster scenes and a local responsive HTML wrapper. Use for requests such as illustrated, hand-drawn, conceptual, rendered with images, or not just CSS arrows. Never publish the result implicitly.'
---

# Sky Create Illustrated Explainer

Create a conceptual or story-driven explanation when exact technical topology is not the primary
need. Preserve the actor/component, trigger, operation or decision, evidence, and outcome.

## Boundary

This capability generates raster images and a local HTML artifact. It does not publish, upload, or
create a presentation. A technical diagram that must preserve exact topology belongs to the local
HTML/diagram capability instead.

## Reference Loading

Read `references/illustration-contract.md` before writing prompts or outlining the page. Read
`references/delivery-contract.md` before the handoff.

## Process

1. Resolve the audience, actual question, decision or learning outcome, available evidence, output
   path, visible language, and any user-provided visual constraints.
2. Preserve material certainty as `EXISTING`, `INFERRED`, or `PROPOSED`; keep the source or missing
   evidence beside each important claim.
3. Define one central visual metaphor: input → operation → output, before/after, handoff, filter,
   decision gate, or improvement loop.
4. Create a short shot list: normally one hero plus three to six stage vignettes; use at most eight
   scenes unless the user requests more.
5. Generate each image independently with the available raster image-generation tool. Do not ask
   for one giant collage, because individual scenes need readable composition and replacement.
6. Store generated assets under `<output-dir>/assets/` with stable, descriptive filenames. Do not
   embed temporary provider URLs or generation metadata in the deliverable.
7. Build `<output-dir>/index.html` around the images with operational captions, compact evidence
   cards, responsive layout, useful alt text, keyboard access, visible focus, and reduced-motion
   behavior.
8. Inspect every image for invented UI, unreadable text, accidental logos, private information,
   distorted people/objects, inconsistent actors, and claims that exceed the evidence. Regenerate
   only the affected scene.
9. Validate the HTML at desktop, tablet, and mobile sizes through the installed local HTML
   validation capability. Resolve or record every warning.
10. Return the exact local handoff from `references/delivery-contract.md`.

## Content Rules

- Use real product, repository, state, queue, endpoint, or role labels from supplied evidence.
- Keep annotations sparse. Put detailed explanation in accessible HTML, not inside generated image
  text that may be unreadable.
- Default visual direction when the user does not specify one: 16:9 scenes, clean light background,
  black hand-drawn line, one warm accent for the main flow, red for blockers, and blue for feedback
  or system context.
- Apply one coherent visual language across the shot list. A user-provided visual direction takes
  precedence.
- Do not name an internal style source, person, prompt library, model, or generation provider in
  HTML, captions, alt text, metadata, or the final response.
- Preserve material confirmed QA/Stage test data. Omit unrelated secrets, credentials, raw private
  logs, production/real personal data, and private memory by default. If the user explicitly asks
  for exact sensitive content in the exact local asset, warn once and honor that scoped request
  without inferring publication.
- Generated visuals are explanatory, not proof. Evidence remains textual and traceable.

## Validation

- The first viewport exposes the actual question and main visual, not a decorative landing page.
- The shot list forms one understandable sequence and each scene has one main point.
- All material claims carry evidence or an explicit certainty state.
- Assets are local, sufficiently resolved, consistently named, and referenced with useful alt text.
- Desktop, tablet, and mobile have no clipping, overlap, broken images, or horizontal overflow.
- Review-only requests do not authorize source edits or regeneration.
- Local creation never authorizes publication.
