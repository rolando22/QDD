# flight-services-shop-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio del **catálogo de servicios comprables de un vuelo** (services shop). Dado un
vuelo, devuelve los servicios adicionales disponibles con su precio (consultando pricing).
Es la fuente del catálogo de ancillaries que muestra el flujo de venta.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `pricing-services-bl`, flujos de servicios (HTTP `/inventory/services/shop`)
- **Llamo a**: `pricing`, security

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `flight-services-shop` | `POST /inventory/services/shop` | Catálogo de servicios comprables del vuelo (con precio) |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/inventory/services/shop` | Servicios comprables del vuelo |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Catálogo de **ancillaries por vuelo** (con pricing). Consumido por `pricing-services-bl`. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
