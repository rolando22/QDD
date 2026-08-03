# inventory-fares-bff
> Versión: (bff) | Última actualización: 07-07-2026

**BFF de inventario de tarifas**. Agrega para el frontend la información de tarifas y
disponibilidad: fecha para el calendario de precios, fares-shop (cotización) y validación
de tiempos mínimos de conexión (MCT). Es la fachada de tarifas/inventario que consumen los
buscadores.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: buscadores/venta (HTTP `/lowest-fares`, fares-shop)
- **Llamo a**: `inventory-ms`, `ops-crud-station`, `booking-bl`, `airport-route-ms`

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `date-for-calendar` | Fechas/tarifas para el calendario de precios |
| `fares-shop` | Cotización de tarifas |
| `MCT-validator` | Valida el tiempo mínimo de conexión (Minimum Connecting Time) |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/lowest-fares` | Tarifas para el calendario |
| (fares-shop) | `/...` | Cotización |

---

## Flujo principal
```
1. Buscador → POST /lowest-fares
2. inventory-ms + airport-route-ms → tarifas/rutas
3. MCT-validator → valida conexiones
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- BFF de **tarifas/inventario** para el buscador; valida MCT (conexiones). Complementa a `pricingfares-bl` y `shopping-calendar-bl`. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
