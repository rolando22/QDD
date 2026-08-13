# Mutation Report — <TICKET>

**Fecha:** <YYYY-MM-DD>
**Modo:** <--ticket | --spec | --full>
**Microservicio:** <nombre del MS (del campo "name" en package.json)>

---

## Stats

| Métrica | Valor |
|---|---|
| Mutation Score | **<score>%** |
| Total mutantes | <total> |
| Killed | <killed> ✅ |
| Survived | <survived> ⚠️ |
| No Coverage | <noCoverage> 🔴 |
| Timeout | <timeout> ⏱️ |

---

## Mutantes sobrevividos

> Un mutante sobrevivido = el código fue modificado por Stryker y ningún test lo detectó.
> Esto indica que el test no verifica ese comportamiento específico.

<Si survived == 0:>
✅ Ningún mutante sobrevivió. La suite detecta todos los cambios introducidos.

<Si survived > 0:>

| Archivo | Línea | Mutator | Cambio aplicado |
|---|---|---|---|
| `<file>` | <line> | <mutatorName> | `<original>` → `<replacement>` |
...

---

## Mutantes sin cobertura

<Si noCoverage == 0:>
✅ Todo el código mutado tiene al menos un test que lo ejecuta.

<Si noCoverage > 0:>
🔴 **<noCoverage> mutantes sin cobertura** — ningún test ejecuta esas líneas.
Estos son los más urgentes: no hace falta mejorar los asserts, hace falta escribir tests.

| Archivo | Línea | Mutator |
|---|---|---|
| `<file>` | <line> | <mutatorName> |

---

## Specs sin resolver (UNRESOLVED)

<Si no hay:>
✅ Todos los specs fueron resueltos a un SUT.

<Si hay:>
Los siguientes specs no pudieron ser mapeados a un archivo fuente (SUT).
**No abortaron el run** — el resto se analizó igual.

- `<spec-path>` — motivo: <FALLBACK_2_MISS | sin imports relativos | SUT no existe>

---

## Acciones recomendadas

1. **Mutantes sobrevividos en `<archivo>`:** revisar las assertions del spec para `<mutatorName>`.
   Por ejemplo, si sobrevivió un `ConditionalExpression` en línea N, el test puede estar
   verificando el happy path pero no el caso donde la condición es falsa.

2. **Sin cobertura en `<archivo>` líneas N-M:** escribir un test que ejecute esa rama.

3. **Score < 70%:** considerar agregar tests paramétricos para cubrir variantes del SUT.

---

## Reporte HTML completo

`.sky-qa/<TICKET>/mutation-report.html` — abrir en el browser para exploración interactiva.
