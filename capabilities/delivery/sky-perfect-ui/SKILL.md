---
name: sky-perfect-ui
description: 'Implement or strictly review a Sky UI against an approved Figma node or equivalent design evidence. Use for pixel-perfect UI fixes, visual regressions, or design-system fidelity; do not change the design source, commit, push, or claim pixel accuracy from an unmeasured visual impression.'
---

# Sky Perfect UI

## Owner

Own the local design-fidelity loop for a bounded UI surface: resolve the
approved design source, map it to the active Sky design-system tokens, make
the scoped frontend correction when requested, and measure the rendered result.
It may edit the in-scope UI code, but never changes Figma, publishes a design
system, commits, pushes, deploys, or broadens product behavior.

`sky-iterate-local-findings` owns the broader interactive branch/rebase loop;
`sky-run-local-microfrontend` owns root-config and local import-map runtime
proof; `sky-run-local-validation` owns the final code gate. Use this
capability's visual result as input to those owners; it is not QA or deployment
evidence.

## Invocation

- Argument hint: `<component-or-route> --design <figma-node-url|approved-capture> [--review-only] [--viewports <width,...>]`

Use `--review-only` when no code change is authorized. When the design URL is a
Figma node and Figma access is available, inspect that node rather than relying
on a manually transcribed specification. An approved screenshot is an
acceptable fallback only if it identifies the viewport, browser state, and
content/fixture; otherwise the skill may report gaps but cannot certify visual
fidelity.

## Required reading

Read [references/pixel-perfect-contract.md](references/pixel-perfect-contract.md)
before inspecting, editing, or reviewing a surface. It defines the evidence
baseline, exact comparison dimensions, state coverage, token rules, and final
report format.

For a root-config or route MFE, use `sky-run-local-microfrontend` to establish
the local runtime and exact override. Do not substitute a compiler message or a
dev-server landing page for browser evidence.

## Procedure

1. Resolve the design source, component/route, repository conventions, target
   viewport(s), device pixel ratio, browser zoom, fixture/content, and states.
   Inspect computed styles and the current token source; do not infer values by
   eye or from a similarly named component.
2. Produce a compact design-to-code inventory for geometry, typography, color,
   and state rules. For every design-system value, identify the repository's
   token and verify that its resolved value equals the approved design value.
3. If implementation is authorized, make the smallest scoped change. Prefer an
   existing semantic design-system token or component API. A literal is allowed
   only when the repository documents it as an intentional exception; record
   why no token applies. Do not alter unrelated breakpoints or component states.
4. Render locally at each resolved viewport and state. Capture the same content
   and viewport as the reference, inspect computed CSS, and compare screenshots
   by overlay or pixel diff where available. Treat a mismatch as open until the
   measured property or visual delta is explained.
5. Exercise every applicable interactive and data state exposed by the surface:
   default, hover, focus-visible, active, disabled, filled, loading, success,
   and error. Do not invent unsupported states; record those as not applicable.
6. Run only focused, non-mutating checks for touched code. End with the exact
   report from the reference. `PIXEL_EXACT` requires complete measured evidence
   for the declared scope; otherwise use `NEEDS_ITERATION` or `BLOCKED`.

## Strict boundaries

- The rendered comparison is valid only with equal viewport, DPR, zoom, state,
  locale, content, and loaded fonts. Never compare arbitrary screenshots.
- Check the real computed values for dimensions, spacing, radii, borders,
  typography, and colors. A token name alone is not proof; its resolved value
  must match the approved hex/alpha or metric.
- Verify responsive behavior at each specified design width and immediately on
  either side of every relevant breakpoint. Avoid compensating with isolated
  magic values that break the design-system scale.
- Never call a screenshot visually "close" pixel-perfect. Quantify or localize
  the remaining delta and keep the claim bounded to the evidence.
