# Grafana log result contract

Use this exact structure and order:

```markdown
## Grafana logs: <service> @ <QA|TSTS|STAGE>

**Status**: MATCH | NO_MATCH | NOT_EXECUTED
**Source / tenant**: <verified data source and tenant or No verificado>
**Window UTC**: <start> – <end>
**Correlator**: <type and value or No disponible>
**Query / limit**: <executed query and row limit or No ejecutada>

### Confirmado
- <timestamp, service, identifier, and representative log observation; or Ninguno>

### Inferencia
- <possible explanation with its evidence boundary; or Ninguna>

### Faltante
- <missing access, environment/source verification, hop, or independent payment state; or Ninguno>

### Siguiente corte
1. <smallest read-only step or separately authorized operator action>
```

`MATCH` requires at least one correlated row from a verified environment and
source. `NO_MATCH` means only that the executed bounded query returned no
matching rows. `NOT_EXECUTED` means access, source isolation, or a required
input was unavailable. Preserve case-relevant non-Prod test data in the local
result under the loaded data-authority standard, omitting unrelated records.
Never report a query draft as executed evidence or infer pod health from logs.
