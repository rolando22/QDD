# automatizacion-backend
> Versión: Karate (Java/Maven) | Última actualización: 14-07-2026

Suite de **automatización de pruebas de API (backend)** de Sky. Valida por HTTP los microservicios del dominio de orden/venta: captura de reserva, order, retrieve PNR (SWS), detalle de asientos/servicios, booking management, initial sale registry, metasearch, select flight, add passenger detail, etc. No es un servicio productivo: es el proyecto de QA que ejerce las APIs backend end-to-end.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Prueba a**: los microservicios del dominio orden/venta (`reservation-capture-ms`, `reservation-order`, `sws-integration-retrieve-pnr`, `services-seat-detail-ms`, `booking-management`, `initial-sale-registry-management`, `metasearch-ms`, `select-flight-ms`, `add-passenger-detail-ms`, `services-detail-ms`, …).
- **Ejecuta contra**: los ambientes configurados (`properties/`).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework de test | **Karate** (BDD `.feature` para APIs) |
| Runner | **JUnit 5** + **Maven** |
| Lenguaje | Java |
| CI | GitLab pipeline (badge en README) |

---

## Estructura principal

```
src/test/
└── features/orden/     # escenarios Karate por MS:
    ├── reservation_capture_ms.feature
    ├── reservation_order.feature
    ├── sws_integration_retrieve_pnr.feature
    ├── services_seat_detail_ms.feature
    ├── booking_management.feature
    ├── initial_sale_registry_management.feature
    ├── metasearch_ms.feature · select_flight_ms.feature
    ├── add_passenger_detail_ms.feature · services_detail_ms.feature
properties/             # config de ambientes/URLs
```

---

## Ejecución

```bash
mvn test        # ejecuta las features Karate vía JUnit 5
```

---

## Notas especiales

- **API testing con Karate (Java/Maven)**, no un stack Node/JS como las suites de frontend (`automatizacion-frontend`/`-app-retail`).
- Cobertura centrada en el **dominio orden/venta**: es el complemento backend de los E2E de frontend.
