# refinitiv-rate-extractor-jobDeprecado
> Versión: 1.0.0 (NestJS 7) · **DEPRECADO** | Última actualización: 14-07-2026

⚠️ **Repo deprecado** (sufijo `Deprecado`). Job extractor que **obtenía los tipos de cambio de moneda desde Refinitiv** (proveedor de datos financieros) y los publicaba por RabbitMQ para el dominio de conversión de moneda. Reemplazado por el extractor de tasas vigente. Documentado para trazabilidad histórica.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Estado**: DEPRECADO — no debería estar activo.
- **Fuente**: **Refinitiv** (`currency-exchange-rates.client`) — tipos de cambio.
- **Publicaba (RabbitMQ)**: exchanges de tasas (`app.module` configura exchanges Refinitiv).
- **Base de datos**: MongoDB (Mongoose 5).

---

---

## Stack

- Runtime: **Node.js + NestJS 7** (Clean Architecture)
- Fuente: **Refinitiv** (REST, `currency-exchange-rates.client`)
- Mensajería: RabbitMQ (exchanges de tasas)
- Base de datos: **MongoDB** (Mongoose 5)

---

## Casos de uso (interactors)

| Interactor | Descripción |
|-----------|-------------|
| `get-refinitiv-exchange-rates` | Obtenía las tasas de Refinitiv y las publicaba |

---

## Flujo principal (histórico)

```
1. (scheduled) → get-refinitiv-exchange-rates
2. Consulta Refinitiv (currency-exchange-rates.client)
3. Persiste en Mongo + publica exchange de tasas
```

---

## Notas especiales

- **DEPRECADO**: ver el extractor de tasas vigente en el dominio de conversión de moneda antes de borrarlo. Confirmar que ningún consumidor dependa aún de sus exchanges.
- **NestJS 7 / Mongoose 5**: stack antiguo, coherente con su condición legacy.
- Candidato a archivar/eliminar.
