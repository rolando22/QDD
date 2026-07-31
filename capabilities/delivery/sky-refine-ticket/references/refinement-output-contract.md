# Refinement Output Contract

Use this exact structure:

```markdown
# Análisis <PROJECT-123> — <resumen>

**Tipo**: Story | Bug | Task
**Epic**: <PROJECT-456 — resumen | No aplica>
**Veredicto**: READY | READY_WITH_ASSUMPTIONS | NOT_READY
**Complejidad**: XS | S | M | L | XL
**Estimación**: <SP sugeridos>

## Confirmado

- <requisito o evidencia directa>

## Alcance

### Incluido

- <comportamiento>

### Fuera de alcance

- <exclusión o `Ninguno confirmado`>

## Criterios de aceptación

- [ ] <resultado observable>

## Repositorios y contratos candidatos

| Impacto | Repositorio | Superficie | Motivo/evidencia |
| --- | --- | --- | --- |
| Low / Medium / High | `<repo>` | HTTP / RabbitMQ / MongoDB / UI / Config | `<path:line>` o inferencia declarada |

## Riesgos

1. <riesgo de contrato, vertical, ambiente o coordinación>

## Origen del comportamiento y compatibilidad

- **Evidencia de historia y contrato**: <commit/diff y productor → consumidor → efecto>
- **Comportamiento incorrecto introducido por la iniciativa**: Sí | No | No confirmado
- **Decisión**: Eliminar | Retener sólo por excepción explícita | No aplica
- **Evidencia de excepción**: <DoR/instrucción exacta | Ninguna>

## Supuestos y preguntas

### Supuestos

- <supuesto que permite continuar>

### Preguntas que bloquean

1. <pregunta material o `Ninguna`>

## Checklist ready-to-start

- [ ] <evidencia, decisión o dependencia>
- [ ] <prueba/contrato que debe cubrirse>

## Razón de la estimación

<repos, archivos/superficies, contratos y coordinación que sustentan el tamaño>

## Siguiente operación recomendada

- `sky-take-ticket <PROJECT-123>` si está listo y la implementación fue solicitada.
- `sky-plan-change` si cruza repositorios o contratos y falta el plan.
- `sky-trace-contract` si el riesgo principal es una frontera aún no demostrada.
```

Keep all headings. Use `Ninguna`, `No aplica`, or `Ninguno confirmado` instead
of silently dropping a field.

Use the stable estimate mapping: `XS = 1`, `S = 2`, `M = 3-5`, `L = 8`, and
`XL = 13+ or split`. The written reason must account for repositories,
files/surfaces, contract boundaries, vertical sharing, migration, and rollout
coordination rather than ticket wording alone.
