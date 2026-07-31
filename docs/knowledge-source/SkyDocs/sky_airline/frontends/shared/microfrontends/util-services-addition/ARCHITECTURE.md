# util-services-addition
> Version: sin version declarada | Ultima actualizacion: 06-05-2026

Libreria single-spa compartida que guarda en memoria browser los payloads de asientos y servicios adicionales durante la venta o MMB. Su objetivo es pasar el contexto de itinerario, pasajeros, seleccion de asientos, seleccion de ancillaries e informacion de seguros entre MFEs sin hacer llamadas HTTP propias.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posicion en el sistema

- **Me llaman**: MFEs de venta/ancillaries/seats que importan `@skyairline/util-services-addition`.
- **Llamo a**: ninguno; no tiene HTTP, RabbitMQ ni persistencia externa.
- **Downstream de mi**: consumidores browser que leen los atoms para continuar asientos, servicios, carrito, seguros o MMB.

---


---

## Stack

| Componente | Tecnologia |
|------------|------------|
| Runtime | Browser module |
| MFE contract | single-spa/SystemJS package |
| Estado | nanostores atoms |
| Package name | `@skyairline/util-services-addition` |

---

## Contrato exportado

| Funcion | Lee/escribe | Dato funcional |
|---------|-------------|----------------|
| `setISSeatsRequest` / `getISSeatsRequest` | `seatsInitialization` | Payload inicial para asientos: pasajeros, itinerarios, contexto, registryId, PNR y redirecciones. |
| `setISServicesRequest` / `getISServicesRequest` | `servicesInitialization` | Payload inicial para servicios adicionales: pasajeros, itinerarios, contexto, registryId y PNR. |
| `setPassengersSeatsSelectionIS` / `getPassengersSeatsSelectionIS` | `seatsSelection` | Asientos seleccionados por pasajero, segmento y hash. |
| `setPassengersServicesSelectionIS` / `getPassengersServicesSelectionIS` | `servicesSelection` | Ancillaries seleccionados por pasajero y tramo. |
| `setInsurancePassengers` / `getInsurancePassengers` | `insurancePassengers` | Datos documentales de pasajeros para seguros en MMB. |

---

## Modelo de datos

- `Request` de seats/services contiene `passengers`, `itineraryParts`, `context`, `registryId`, `pnr` opcional y rutas de redireccion.
- `SeatsSelection` guarda `registryId`, `hashID` y `selectedSeats` con `seatCode`, tramo y pasajero.
- `ServicesSelection` guarda `hashID`, `registryId` y `selectedServices` con `ancillaryCode`, tramo y cantidades por pasajero.
- `InsurancePassengers` conserva nombre/apellido y documento de pasajeros para flujos de seguros.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant Sale as Initial Sale / MFE origen
    participant Util as util-services-addition
    participant Seats as seats MFE
    participant Anc as ancillaries MFE
    participant Cart as carrito/pago

    Sale->>Util: setISSeatsRequest / setISServicesRequest
    Seats->>Util: getISSeatsRequest
    Seats->>Util: setPassengersSeatsSelectionIS
    Anc->>Util: getISServicesRequest
    Anc->>Util: setPassengersServicesSelectionIS
    Cart->>Util: lee selecciones para totales/continuidad
```

---

## Notas especiales y riesgos

| Riesgo | Evidencia | Impacto |
|--------|----------|---------|
| Estado solo en memoria | `nanostores` atoms sin persistencia a localStorage ni backend. | Un reload pierde el contexto si otro MFE no lo reconstruye. |
| Tipado expuesto pero sin validacion runtime | DTOs son clases TypeScript sin validadores. | Un MFE puede guardar payload incompleto y romper al consumidor siguiente. |
| Package sin version en `package.json` | `version` no existe. | Dificulta trazabilidad de contratos entre MFEs publicados. |
