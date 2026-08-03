# fare-quote-range-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **cotización de tarifas por rango de fechas**. Cotiza las tarifas para un
rango de fechas (para poblar el calendario de precios) contra Sabre (SOAP), parseando los
tipos de pasajero (PTC). Es la variante de rango de `fare-quote-ms`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: calendario/buscadores (HTTP `v1/fare-shop/by-daterange`)
- **Llamo a**: Sabre (SOAP — `soap-conex`)

---

## Stack
- Node.js + NestJS · Integración Sabre (SOAP/XML) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/fare-shop/by-daterange` | Cotización por rango de fechas |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Cotización por **rango de fechas** (alimenta el calendario). Par con `fare-quote-ms` (fecha puntual).
