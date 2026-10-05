# Pixel-perfect UI contract

Use this contract for a bounded surface with an approved Figma node or an
equally traceable visual reference. The source of truth is the approved design;
the active Sky design system is the implementation source of truth. Resolve all
values from those sources and the rendered browser, never from visual memory.

## Evidence baseline

Record before comparing:

| Fact | Required evidence |
| --- | --- |
| Design reference | Figma node URL/version or approved capture with owner and timestamp. |
| Render baseline | Exact route, viewport CSS pixels, DPR, 100% zoom, browser, locale, fixture/content, and color scheme. |
| Component identity | Repository file/component and the DOM region under comparison. |
| Font readiness | Browser reports the intended font loaded; fallback rendering is not acceptable comparison evidence. |
| Runtime | Local URL or MFE override is served and is the artifact seen in browser network evidence. |

If a reference only covers desktop, do not infer mobile requirements. If a
fixture varies in text length, asynchronous state, or personalization, freeze
or describe it before comparing.

## Mandatory inspection matrix

Inspect every applicable item through design measurement and browser computed
styles. Use a screenshot overlay/pixel diff when available; computed values
localize the mismatch and do not replace visual evidence.

| Dimension | Verify exactly |
| --- | --- |
| Geometry | x/y alignment, width, min/max width, height, padding, margin, gap, grid/flex alignment, overflow, and breakpoint behavior. |
| Surface | background, border width/style/color, corner radius, shadows, opacity, icons, and image fit/crop. |
| Typography | family, loaded face, size, line-height, weight, letter spacing, case, wrapping, truncation, and baseline alignment. |
| Color and tokens | Exact hex including alpha/compositing, foreground/background contrast, and a semantic DS token whose resolved value is the same. |
| Interaction/data | default, hover, focus-visible, active, disabled, filled, loading, success, and error when the surface supports each state. |
| Responsiveness | Every supplied design width plus one CSS pixel below and above each relevant breakpoint. |

For colors, normalize browser `rgb()`/`rgba()` to hex/alpha before comparing.
The token must resolve to the specified color in the active theme; a similarly
named token with a different resolved hex is a defect. Do not replace a token
with a literal merely to satisfy one screenshot unless the design system has no
valid semantic token and the exception is documented in the report.

## Comparison discipline

1. Use matching viewport CSS dimensions, DPR, zoom, content, locale, and UI
   state. Note any browser-specific rendering constraint.
2. Capture reference and implementation without selection outlines, devtools,
   transient animations, or loading placeholders. Freeze animation or capture
   its specified terminal state when the design defines one.
3. Overlay or pixel-diff the same region. Inspect non-zero regions and tie each
   material delta to a CSS property, asset, content difference, or accepted
   rendering limitation. Never waive an unexplained delta.
4. Check computed styles on the rendered element and relevant ancestors. A
   correct child `gap` does not prove an incorrect parent padding is acceptable.
5. After a correction, repeat the affected state and every adjacent responsive
   breakpoint. Preserve unrelated existing visual behavior.

## Exact Spanish report

Use this exact structure at the end of every invocation:

```markdown
# Revisión pixel-perfect — [componente o ruta]

**Estado terminal:** PIXEL_EXACT | NEEDS_ITERATION | BLOCKED

## Baseline de comparación

| Diseño | Render | Viewport / DPR / zoom | Estado y fixture | Fuente cargada |
| --- | --- | --- | --- | --- |
| [Figma/captura identificada] | [URL/ruta] | [valor] | [valor] | [valor] |

## Matriz de fidelidad

| Área | Diseño esperado | Implementación medida | Token DS / fuente | Estado |
| --- | --- | --- | --- | --- |
| Geometría | [medidas] | [medidas] | [archivo/regla] | CUMPLE / DIFERENCIA / NO_APLICA |
| Tipografía | [valores] | [valores] | [token/fuente] | CUMPLE / DIFERENCIA / NO_APLICA |
| Color y superficie | [hex/alpha] | [hex/alpha] | [token] | CUMPLE / DIFERENCIA / NO_APLICA |
| Estados | [estados aplicables] | [resultado] | [selector/regla] | CUMPLE / DIFERENCIA / NO_APLICA |
| Responsive | [anchos] | [resultado] | [breakpoint/regla] | CUMPLE / DIFERENCIA / NO_APLICA |

## Evidencia visual

- [captura/overlay/diff y región inspeccionada]

## Cambios aplicados

- [archivo:línea y ajuste, o Ninguno — revisión solamente]

## Confirmado

- [hecho medido y su fuente]

## Inferencia

- [conclusión indirecta o Ninguna]

## Faltante

- [referencia, estado, fuente, viewport o prueba pendiente; Ninguno solo con PIXEL_EXACT]
```

`PIXEL_EXACT` requires every applicable matrix cell to be `CUMPLE` or
`NO_APLICA`, a complete baseline, and visual evidence at every declared
viewport/state. `NEEDS_ITERATION` means a measurable or unexplained difference
remains. `BLOCKED` identifies the missing reference, deterministic fixture,
local runtime, font, or browser evidence.
