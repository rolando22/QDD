---
name: sky-create-presentation
description: 'Create or review an explicitly requested Sky slide deck from supplied or workspace evidence. Classify the deck, preserve product vocabulary and certainty, render it, and verify narrative and legibility. Do not publish or upload the deck implicitly.'
---

# Sky Create Presentation

Create a reviewable presentation for a concrete audience and decision. The runtime presentation
authoring tool owns the slide file mechanics; this capability owns the Sky brief, evidence and
certainty contract, narrative quality, rendered review, and local delivery.

## Boundary

- A request to create a deck authorizes a local presentation artifact only.
- A review-only request returns findings and does not edit the source.
- Publication, upload, email, Confluence, cloud storage, and public links require a separate exact
  destination and authorization.
- If no presentation authoring/rendering tool is available, return the completed brief and
  `BLOCKED`; do not substitute an HTML page while claiming a deck was created.

## Reference Loading

Read `references/editorial-quality.md` before outlining and during the final
copy pass. Apply it to free-form copy while preserving the exact output contracts.

Read `references/presentation-quality-contract.md` before outlining. Read
`references/delivery-contract.md` before delivery.

## Process

1. Classify the deck: sales deck, product demo, executive pitch, concept proposal, report, training,
   or technical visual.
2. Resolve audience, their existing context, decision or learning outcome, CTA, evidence, missing
   evidence, delivery format, duration, language, and display constraints.
3. Collect verified product vocabulary from inspectable sources. Preserve capitalization and
   terminology across titles, body, diagrams, screenshots, and notes.
4. Mark material claims `EXISTING`, `INFERRED`, or `PROPOSED` with their evidence. Never present a
   proposal or inference as implemented.
5. Use direct claims, concrete evidence, and real product labels; remove artificial
   drama, slogans, and unsupported superlatives. Prepare the exact brief in
   `references/presentation-quality-contract.md` and create an outline
   where every slide has one main point and a conclusion-led title.
6. For relevant or high-impact work, perform a bounded narrative review after the outline. Each
   finding must identify the slide, observed issue, and actionable correction.
7. Create or edit the deck with the available presentation authoring tool. Use the minimum slides
   needed for the requested decision; do not force one generic recipe onto every deck type.
8. Render the actual slides to images or PDF. Inspect full-slide and thumbnail scales, long product
   terms, evidence labels, diagrams, images, footers, and speaker notes when present.
9. Perform a layout and legibility review. Correct the source and render again when a hard issue is
   found; do not approve only the editable source.
10. Return the exact local delivery contract.

## Editorial Rules

- Prefer a direct claim, concrete action or evidence point, and consequence for the audience.
- Avoid artificial drama, false contrast, repeated slogan fragments, unsupported superlatives, and
  vague transformation claims.
- Titles express the conclusion, not a generic topic such as “Overview” or “Architecture”.
- Important claims have evidence, an example, or an explicit certainty state.
- The CTA is specific and proportionate to current certainty.
- Use real product labels rather than invented umbrella terms.

## Review Rules

- Narrative review: sequence fits the deck type and leads to the intended decision.
- Visual review: no overlap, clipping, unreadable text, low-resolution imagery, weak hierarchy, or
  inconsistent alignment.
- Evidence review: sources and certainty remain visible enough to distinguish current behavior from
  interpretation and proposal.
- Accessibility review: meaningful reading order, useful alternatives for material visuals, and
  sufficient contrast.
- A generic “looks good” is not a review result.
