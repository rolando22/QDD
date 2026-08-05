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
- `Estado payment`: last payment-status value observed by the read-only polling call or
  `No consultado`.
- `Evidencia`: redacted commands/statuses and safe identifiers only; never secrets or raw response
  payloads.
- `Pendiente / riesgo`: exact missing prerequisite, partial-state risk, or `Ninguno identificado.`
- `Pasajeros sintéticos`: count/type and synthetic marker only, without identity data.
- `Estado terminal`: final deterministic script state such as completed, blocked, partial, or
  failed.
- `Llamadas realizadas`: endpoint operation names and status codes, without credentials, tokens,
  request bodies, or personal data.
- `Estado parcial`: every created remote identifier and last confirmed step, or
  `Sin estado parcial.`

For a dry-run, populate the same two blocks and state explicitly under `Evidencia` that no endpoint
was called. If a registry exists but no PNR was obtained, never hide the registry or last payment
status.
