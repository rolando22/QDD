# automatizacion-frontend
> Versión: playwright-cucumber-e2e-boilerplate | Última actualización: 14-07-2026

Suite de **automatización de pruebas End-to-End (E2E) del sitio web** de Sky. Valida por navegador los flujos del canal retail y MMB: selector de vuelos, header retail, detalle de pasajeros, proceso de pago, disponibilidad de asientos y ancillaries, dashboard/búsqueda de MMB, pasajeros del canal business y detalle de reserva. No es un servicio productivo: es el proyecto de QA que ejerce los frontends/MFEs desde el navegador.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Prueba a**: el **sitio web de Sky** (MFEs retail/MMB/business) desde el navegador.
- **Ejecuta contra**: los ambientes web configurados (`src/config`).
- No consume microservicios por contrato: interactúa por UI (Playwright).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Runner de test | **Cucumber-JS 7** (BDD `.feature`) |
| Automatización web | **Playwright** 1.52 |
| Patrón | **Page Object Model** (`src/pages`) |
| Reportes | cucumber-html-reporter (`reports/`) |
| Lenguaje | JavaScript |

---

## Estructura principal

```
src/
├── config/            # ambientes/URLs de prueba
├── features/          # escenarios Gherkin: is-flight-selector, flight-box, app-retail-header,
│                      #   passenger-detail, app-retail-payment-process, seats-availability,
│                      #   ancillaries-availability, mmb-dashboard, mmb-search-booking,
│                      #   app-business-passengers, app-reservation-order
├── step-definitions/  # steps Cucumber
├── pages/             # Page Objects (selectores/acciones por pantalla)
├── hooks/             # setup/teardown (browser Playwright)
└── utils/
reports/               # cucumber-report.json / .html
```

---

## Ejecución

```bash
npm install
npm test                 # cucumber-js
npm run test:chrome      # cucumber-js --parallel 1
npm run tests            # con reporte HTML (reports/cucumber_report.html)
```

---

## Notas especiales

- **Web, no mobile**: es el par web de `automatizacion-app-retail` (que es mobile con Appium/WDIO). Este usa **Playwright + Cucumber**.
- **Page Object + BDD**: mantener selectores en `src/pages` al cambiar los MFEs.
- Cobertura amplia: cruza retail, MMB y business en un solo proyecto.
