# Local iteration contract

Run the implemented branch locally with proof, iterate on developer-reported
findings, and hand off uncommitted. Resolve every value from current
repository evidence; never substitute a memorized port, host, bundle name, or
breakpoint value.

## Run locally with proof

Delegate host/MFE resolution and override mechanics to the
local-override-recipes reference owned by `sky-microfrontends` (`<APP_NAME>`, `<DEV_ORIGIN>`,
`<BUNDLE_PATH>`, `<OVERRIDE_MECHANISM>`, ...). On top of those recipes, this
capability requires served-not-just-compiled proof before handing the flow to
the developer:

1. Start servers in the background with logs in a scratch location; wait for
   the resolved ports to answer.
2. Prove the bundle is served: `<DEV_ORIGIN><BUNDLE_PATH>` returns HTTP 200
   with the expected emitted filename.
3. Prove the override is active: the served shell response contains the local
   override for `<APP_NAME>` (or the override mechanism resolves to
   `<DEV_ORIGIN>` in network evidence).
4. Prove the change is present: grep a signature string of the ticket's
   change in the served bundle body, not in the compiled output on disk.
   "It compiled" is not "it's being served".
5. Keep any local-run override edits uncommitted; they are environment
   scaffolding, not part of the ticket.

Then hand the developer, in Spanish: the URL, the exact click-path to the
change, the expected result, a hard-reload warning (cached remote modules are
the first suspect when old behavior appears), and how to confirm they are on
the local bundle (network panel: the bundle loads from `<DEV_ORIGIN>`, not
from the environment CDN).

## Iterating on findings

1. The developer reports findings, often screenshots comparing environments.
   Diff the evidence precisely — position, width, breakpoint, state — before
   editing anything.
2. Fix at the right layer: a spacing rule scoped to one device class belongs
   in a media query bounded by the design system's breakpoint tokens, not in
   a shrunken magic value; a fixed gutter that collapses across widths wants a
   fluid function over stacked breakpoints. Reuse the repository's existing
   tokens and patterns.
3. When a crash points at translation/CMS-content parsing, verify the content
   per locale before touching code — malformed remote content reproduces as a
   code crash but is not one.
4. After each fix: lint only the touched files with the repository's
   non-mutating lint mode, confirm the dev server recompiled and serves the
   new code (repeat the signature grep against the served bundle), then tell
   the developer what changed and what to re-check.
5. Keep everything uncommitted. Do not add explanatory code comments to
   fixes; explain in chat.
6. Track each finding with exactly one status: `CORREGIDO` (fixed and served
   locally), `PENDIENTE` (reported, not yet resolved), `NO_REPRODUCIDO`
   (could not be reproduced with the available evidence).

## Handoff template (exact Spanish output)

Emit this structure when the developer closes the loop. Answer the
repositories table from branch diffs and `git rev-list --left-right --count`,
never from memory.

```markdown
# Handoff de iteración local — [ticket/rama]

**Estado terminal:** ITERATION_READY | HANDED_OFF | BLOCKED

## Repositorios y ramas

| Repositorio | Rama | Ahead/Behind vs remoto | Push --force-with-lease requerido |
| --- | --- | --- | --- |
| [repo] | [branch] | [ahead N / behind M] | Sí / No / No aplica (sin rebase) |

## Hallazgos

| Hallazgo | Evidencia | Diagnóstico | Cambio aplicado | Estado |
| --- | --- | --- | --- | --- |
| [H-01] | [captura/descripción] | [causa precisa] | [archivo(s) y regla] | CORREGIDO / PENDIENTE / NO_REPRODUCIDO |

## Inventario de cambios sin commit

| Repositorio | Archivo | Motivo |
| --- | --- | --- |
| [repo] | [path] | [hallazgo H-XX / override local de ejecución] |

## Próximos pasos del desarrollador

1. Revisar el diff sin commit en cada repositorio listado.
2. [comando exacto de commit por repositorio, a ejecutar por el desarrollador]
3. [git push --force-with-lease solo si la tabla lo marca como requerido]
4. [descartar los overrides locales de ejecución antes de commitear]

## Confirmado

- [hecho y fuente]

## Inferencia

- [conclusión indirecta o Ninguna]

## Faltante

- [prueba exacta pendiente o Ninguna]
```

The capability never runs the commit or push commands it lists. The developer
owns history; all fixes remain in the working tree.
