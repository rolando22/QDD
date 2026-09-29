# Contrato de resultado PNR

Use the canonical Sky block first, with these labels and order unchanged:

```markdown
Resultado PNR:
- Ambiente:
- Ruta / fechas:
- RegistryId:
- PNR:
- Estado payment:
- Evidencia:
- Pendiente / riesgo:
```

Then retain the additional QDD operational fields in a separate block so they do not alter the
canonical standard:

```markdown
Detalle QDD:
- Pasajeros sintéticos:
- Estado terminal:
- Llamadas realizadas:
- Estado parcial:
```

## Population rules

- `Ambiente`: exact authorized non-production environment.
- `Ruta / fechas`: origin, destination, departure date, optional return date, and trip type.
- `RegistryId`: created registry identifier or `No creado`.
- `PNR`: observed PNR or `No obtenido`.
- `Estado payment`: for an unpaid PNR, the last value observed by the read-only polling call or
  `No consultado`; for a paid PNR, the last correlated state observed after the DeUna attempt,
  with `No confirmado` when UI and backend disagree or the payment outcome is unknown.
- `Evidencia`: commands/statuses and case-relevant confirmed QA/Stage test identifiers or fields.
  Do not censor synthetic/test data from shape alone. If a Prod/real-customer contradiction appears,
  preserve it in the local result and mark the environment/input failure; omit only unrelated content.
- `Pendiente / riesgo`: exact missing prerequisite, partial-state risk, or `Ninguno identificado.`
- `Pasajeros sintéticos`: count/type and generated synthetic identity/contact data when relevant.
- `Estado terminal`: final deterministic script state such as completed, blocked, partial, or
  failed.
- `Llamadas realizadas`: endpoint operation names and status codes plus case-relevant confirmed
  QA/Stage test fields and credentials when relevant. Local handling follows the loaded
  data-authority standard and requires no additional gate.
- `Estado parcial`: every created remote identifier (including both attempts if a confirmed
  terminal failure allowed one replacement) and last confirmed step, or
  `Sin estado parcial.`

For a dry-run, populate the same two blocks and state explicitly under `Evidencia` that no endpoint
was called. If a registry exists but no PNR was obtained, never hide the registry or last payment
status.
