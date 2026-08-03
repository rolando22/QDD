# fares-shop-by-fareclass
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **fares-shop por clase tarifaria** (fare class). Cotiza las tarifas
disponibles filtrando/agrupando por clase tarifaria (fare class/RBD), consultando pricing.
Es una vista especializada del shopping de tarifas por clase.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: pricing/venta (HTTP `/inventory/fares/shop/by-fareclass`)
- **Llamo a**: `pricing`

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `fares-shop-by-fare-class` | `POST /inventory/fares/shop/by-fareclass` | Tarifas por clase tarifaria |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/inventory/fares/shop/by-fareclass` | Fares-shop por fare class |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Shopping de tarifas por **clase tarifaria (RBD)**. Complementa a `pricingfares-bl` y `inventory-fares-bff`.
