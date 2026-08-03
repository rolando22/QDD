# flight-retrieve-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **recuperación de vuelos y calendario de ofertas**. Arma las ofertas del
calendario de precios (lowest fares por día, single-OD), aplica override de cargos, y
mantiene una caché de rutas/aeropuertos. Alimenta el calendario del buscador; es el backend
que refresca `shopping-calendar` (vía `flight-retrieve-bl.client`).

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `shopping-calendar-job`, buscadores (HTTP `v1/flight/calendar-offers`, `override-charge`)
- **Upstream mío** (RabbitMQ): itinerarios de vuelo (`flights-itineraries.subscriber`)
- **Llamo a**: `schedule-information`, `airport-route`

---

## Stack
- Node.js + NestJS · MongoDB (Mongoose) · RabbitMQ · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `calendar-offer` / `single-od-calendar-offer` | Ofertas del calendario |
| `override-charge` | Override de cargos |
| `get-airport-route-cache` | Caché de rutas |
| `flights-itineraries.subscriber` | Consume itinerarios |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/flight/calendar-offers` | Ofertas de calendario |
| `POST` | `/v1/flight/override-charge` | Override de cargo |

---

## Flujo principal
```
1. shopping-calendar-job → calendar-offers
2. schedule-information + airport-route → tarifas/rutas
3. devuelve las ofertas del calendario
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Alimenta el **calendario de precios** (par con `shopping-calendar-bl`/`-job`). Consume itinerarios de `schedule-information`. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
