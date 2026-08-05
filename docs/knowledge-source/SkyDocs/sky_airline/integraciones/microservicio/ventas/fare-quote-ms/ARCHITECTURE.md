# fare-quote-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **cotización de tarifas** (fare quote) contra Sabre (SOAP). Calcula la
tarifa más barata por segmento/fecha (`cheapest-fare-by-seg-date`), parseando los tipos de
pasajero (PTC). Es la fuente de cotización de precio de vuelo del buscador.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: buscadores/pricing (HTTP `v1/fare-shop`)
- **Llamo a**: Sabre (SOAP — `soap-conex`)

---

## Stack
- Node.js + NestJS · Integración Sabre (SOAP/XML) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `cheapest-fare-by-seg-date` | Tarifa más barata por segmento/fecha |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/fare-shop` | Cotización de tarifa |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Cotización de tarifas vía **Sabre SOAP** (fare quote). Par con `fare-quote-range-ms` (por rango de fechas). Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
