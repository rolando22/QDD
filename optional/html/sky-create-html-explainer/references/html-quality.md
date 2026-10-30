# HTML quality contract

## 1. Classify before drafting

Classify the artifact as product demo, executive explanation, concept proposal, report, training,
technical visual, or interactive exploration. Record audience/context, intended decision/action,
available/missing evidence, next step, language, screen, interaction, and responsive constraints.

## 2. Product vocabulary and certainty

Collect visible product/source labels before writing and use them consistently. Mark material
claims:

- `EXISTING`: directly supported by source evidence;
- `INFERRED`: reasonable interpretation needing confirmation;
- `PROPOSED`: future concept or recommendation.

Never present `INFERRED` or `PROPOSED` content as implemented. Retain evidence paths, supplied
sources, and relevant Local/QA/Stage credentials in the local working artifact/handoff without a
security gate. Remote publication retains its own authority requirement.

## 3. Human-language editorial pass

Prefer a direct claim, concrete action/evidence, and consequence. Remove artificial cadence,
prefabricated contrast, slogan fragments, unsupported superlatives, and vague claims such as
"transformar" without evidence. Keep factual negation only when it prevents misunderstanding.

## 4. Visual review

The first viewport must expose the main question, flow, finding, or proposal. Every section should
make one main point and every important claim needs evidence, an example, or an explicit certainty
state. Controls and details must support the selected artifact type and audience.

### Palette and typography consistency

Define the page palette once through semantic CSS variables for background,
surface, border, text, subdued text, and three to five accents. Use a deliberate
sans/mono or editorial/mono pairing. Established examples are DM Sans + Fira
Code, Instrument Serif + JetBrains Mono, IBM Plex Sans + IBM Plex Mono,
Bricolage Grotesque + Fragment Mono, and Plus Jakarta Sans + Azeret Mono. Use a
named pairing only when those font files are already available locally;
otherwise select equivalent local/system stacks and do not add a remote font
dependency.

### Mermaid and complex-flow consistency

- With a locally bundled Mermaid renderer, use `theme: 'base'` and derive
  `themeVariables` from the page CSS palette.
- Prefer `flowchart TD`. Use `LR` only for a simple three-to-four-node linear
  flow where horizontal reading materially improves comprehension.
- For ten or more nodes, set diagram text to 18–20 px.
- Center the diagram and provide visible zoom in/out/reset, Ctrl/Cmd-scroll
  zoom, and pointer drag panning when it cannot remain readable at default size.
- Never declare a page-level `.node` CSS class because Mermaid owns that
  selector.
- Prefer `flowchart TD` over `stateDiagram-v2` when labels contain `:`, `()`,
  `<br/>`, or special characters unsupported by the state grammar.
- Diagram behavior must remain keyboard accessible and respect reduced motion.

## 5. Responsive and accessibility QA

Render desktop `1440x900`, tablet `1024x768`, and mobile `390x844`. At each viewport verify:

- no horizontal page overflow, overlap, clipping, narrow word stacks, or unreadable canvas scale;
- readable wrapping, useful width, clear hierarchy, and adequate vertical separation;
- controls do not depend on hover and are keyboard reachable with visible focus;
- images are sufficiently resolved and have meaningful alternatives;
- title, language, main landmark, single H1, contrast, and reduced-motion behavior are valid.

Run:

```bash
node scripts/check_html_layout.mjs <local-html> [local-output-dir]
```

Treat warnings about overlap, wrapping, narrow/tall cards, poor width use, density, hierarchy,
canvas scale, and image resolution as manual review items. Record their resolution or accepted
reason. Do not download a browser/runtime dependency without user approval.

Static checks or unavailable browser support cannot establish a visual PASS.
