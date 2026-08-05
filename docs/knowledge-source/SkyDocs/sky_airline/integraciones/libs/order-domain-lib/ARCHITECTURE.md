# order-domain-lib
> Versión: 18.1.32 (`@skyairline/order-domain-lib`) | Última actualización: 14-07-2026

Librería TypeScript que define el **contrato canónico del dominio Order/Registry** de Sky: las entidades y **DTOs compartidos** de una orden/reserva (order, initial-registry, pasajeros, itinerario, desglose de precio, documentos de ticketing, trazabilidad, mensajes de warning). La consumen los microservicios del dominio de orden/venta para hablar el mismo modelo de datos, evitando divergencias de contrato. Versión 18.x = muy evolucionada y ampliamente usada.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Consumida por (npm)**: los MS del dominio de orden/venta (`order_ms`, `order_bl`, `order-tracker-bl`, `reservation-order-*`, etc.).
- **No tiene runtime propio**: es una librería de tipos/DTOs (sin servidor, sin DB).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Lenguaje | **TypeScript** (compila a `lib/`) |
| Distribución | paquete npm `@skyairline/order-domain-lib` (`main: lib/index.js`, `types: lib/index.d.ts`) |
| Testing | Jest |

---

## Contrato exportado (`src/main`)

| Export | Contenido |
|--------|-----------|
| `order`, `initital-registry` | Entidades de orden y registro inicial |
| `OrderDetailsDto` | Detalle de la orden |
| `PassengerDto` | Pasajero |
| `ItineraryPartDto` | Tramos del itinerario |
| `PriceBreakdownDto` / `NewPriceBreakdownDto` | Desglose de precio (legacy + nuevo) |
| `TicketingDocumentDto` | Documento de ticketing |
| `TraceabilityDto` | Trazabilidad |
| `WarningMessageDto` | Mensajes de advertencia |

> Exportados con prefijo `Domain*` para evitar colisiones al importarlos.

---

## Cómo usar

```ts
import { DomainOrderDetailsDto, DomainPassengerDto } from '@skyairline/order-domain-lib';
```

---

## Notas especiales

- **Contrato central**: un cambio de DTO impacta a todos los MS de orden que la importan → versionar con cuidado (semver; hoy en v18).
- **Coexisten `PriceBreakdownDto` y `NewPriceBreakdownDto`**: migración de esquema de precio en curso.
- Sin runtime: los bugs se propagan por *build-time typing*, no en ejecución.
