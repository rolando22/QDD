# bookings-basic-management-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de la **gestión básica de reservas**. Orquesta la creación de booking enriqueciéndola con caché de reglas de conexión y rutas, y actualiza pasajeros. Es el BL del par con `bookings-basic-management-ms`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: venta (HTTP)
- **Llamo a**: `bookings-basic-management-ms`, caché de rutas/conexiones

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `create-booking` / `update-passengers` | Booking |
| `get-cnx-rules-cache` / `get-airport-route-cache` | Caché de reglas/rutas |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- BL del par con `bookings-basic-management-ms`. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
