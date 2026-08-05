# pricing-services-dynamic-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **pricing dinámico de servicios** (ancillaries). Calcula el precio
dinámico de los servicios adicionales según demanda/ocupación (por ejemplo, asientos
con `seatmax`), para maximizar el ingreso por ancillary. Lo consume `pricing-services-bl`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `pricing-services-bl` (HTTP `pricing/services/dynamic`)
- **Llamo a**: `fulfillment`, `seatmax`, `security`

---

## Stack

- Runtime: Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `dynamic-services` | `POST pricing/services/dynamic` | Precio dinámico de los servicios |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/pricing/services/dynamic` | Pricing dinámico de servicios |

---

## Flujo principal

```
1. pricing-services-bl → POST /pricing/services/dynamic
2. seatmax/fulfillment → demanda/ocupación
3. devuelve el precio dinámico
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- **Pricing dinámico** (revenue management) de ancillaries; usa `seatmax` para asientos. Par con `pricing-services-bl`.
