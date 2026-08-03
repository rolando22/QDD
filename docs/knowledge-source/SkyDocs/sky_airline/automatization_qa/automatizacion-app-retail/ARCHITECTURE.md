# automatizacion-app-retail
> Versión: wdio-app-sky | Última actualización: 14-07-2026

Suite de **automatización de pruebas UI de la app móvil retail** de Sky. Ejecuta escenarios end-to-end sobre la app (Android/iOS) para reducir el tiempo de regresión: login, registro, recuperación de contraseña, selección de país, home, búsqueda de vuelos, mis viajes, check-in (doméstico e internacional) y equipaje. No es un servicio productivo: es el proyecto de QA que valida la app retail.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Prueba a**: la **app móvil retail de Sky** (cliente final).
- **Ejecuta contra**: emuladores/dispositivos locales vía **Appium local**, o la nube **LambdaTest** (remoto).
- No expone HTTP ni consume microservicios por contrato: interactúa con la app por UI (drivers Appium/uiautomator2).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Runner | **WebdriverIO 9** (`@wdio/cli`, `@wdio/local-runner`) |
| Framework de test | **Cucumber** (`@wdio/cucumber-framework`) — BDD `.feature` |
| Driver móvil | **Appium 2** (`appium-uiautomator2-driver`) |
| Ejecución remota | LambdaTest |
| Reporter | `@wdio/spec-reporter` (+ `reports/`) |
| Módulos | ESM (`"type": "module"`) |

---

## Estructura principal

```
src/
├── config/            # configuraciones wdio por flujo (local/, login.conf.js, home.conf.js, ...)
├── features/          # escenarios Gherkin: login, register, recovery_password, country_selection,
│                      #   home, flights, my_trips, check_in_domestic, check_in_inter, luggage
├── step-definitions/  # implementación de los steps Cucumber
├── pages/             # Page Objects (selectores/acciones por pantalla)
├── helpers/           # utilidades (datos de prueba, gestión de sesión)
└── docs/
reports/               # salidas de ejecución
```

---

## Ejecución

```bash
npm run login    # wdio run ./src/config/local/login.conf.js
npm run home     # wdio run ./src/config/local/home.conf.js
# Appium local o LambdaTest remoto (ver README); también corre en Docker
```

---

## Notas especiales

- **Patrón Page Object + BDD**: cada `.feature` (Gherkin) se implementa en `step-definitions` apoyándose en `pages` (selectores por pantalla). Mantener selectores en `pages` al cambiar la app.
- **Config por flujo**: hay un `*.conf.js` por escenario en `src/config/local`, no una config única — cada `npm run <x>` lanza un flujo.
- Cobertura real: no sólo "compra E2E" (descripción previa) sino todo el ciclo de app retail incluido check-in y equipaje.
