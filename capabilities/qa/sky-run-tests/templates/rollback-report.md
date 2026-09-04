# Rollback Report de datos de prueba — [Feature/cambio]

**Ticket/épica:** [KEY]
**Iteración:** [identificador]
**Fecha:** [YYYY-MM-DD]
**Ambiente:** local | QA | Stage
**Estado de limpieza:** Ejecutada y verificada | Pendiente | Fallida | No aplica

## Modificaciones realizadas

| Acción | Recurso/colección | Identificador no sensible | Caso | Limpieza |
| --- | --- | --- | --- | --- |
| INSERT / UPDATE / MOCK / SERVICE_STATE | [recurso] | [correlador] | [TC-XX] | VERIFIED / PENDING / FAILED |

[When there were no mutations, write `Sin modificaciones de estado de prueba.`]

## Limpieza y restauración

| Recurso | Acción exacta | Autoridad | Resultado/read-back |
| --- | --- | --- | --- |
| [recurso] | [delete/restore/stop rule] | [autorización] | [resultado]

Preserve case-relevant confirmed QA/Stage test data. Avoid unrelated
credentials, connection strings, or copy-paste commands by default; an explicit
request may persist an exact value at an exact local target after one warning.
Protect data proven to belong to Prod or real people/customers.

## Verificación final

- [ ] Fixtures created by this run are absent or restored.
- [ ] Mock/interception rules created by this run are removed.
- [ ] Shared services changed by this run are restored and read back.
- [ ] No unrelated state was modified.

## Pendiente

- [exact cleanup action and responsible party, or Ninguno]
