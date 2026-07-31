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

Do not include credentials, connection strings, tokens, personal data, or
copy-paste commands containing secrets. Refer to runtime-provided variables by
name only.

## Verificación final

- [ ] Fixtures created by this run are absent or restored.
- [ ] Mock/interception rules created by this run are removed.
- [ ] Shared services changed by this run are restored and read back.
- [ ] No unrelated state was modified.

## Pendiente

- [exact cleanup action and responsible party, or Ninguno]
