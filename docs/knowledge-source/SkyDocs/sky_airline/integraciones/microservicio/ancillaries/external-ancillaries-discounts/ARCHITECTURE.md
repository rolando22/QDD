# external-ancillaries-discounts
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **reglas de descuento de ancillaries externos**. Devuelve las reglas de
descuento aplicables a los servicios adicionales según convenios/promos externas. Alimenta el
pricing de ancillaries con los descuentos vigentes.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: pricing de ancillaries (HTTP `v1/discounts/ancillaries`)

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/discounts/ancillaries` | Reglas de descuento de ancillaries |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Reglas de **descuento de ancillaries** (convenios externos). Alimenta `pricing-services-bl`.
