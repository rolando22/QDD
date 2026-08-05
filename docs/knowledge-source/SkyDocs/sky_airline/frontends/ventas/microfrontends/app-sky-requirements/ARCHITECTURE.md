# app-sky-requirements
> Versión: 1.0.x | Última actualización: 14-07-2026

Microfrontend **informativo de requisitos de viaje** de Sky. Página presentacional que muestra los requisitos/documentación para viajar (sanitarios, migratorios, visas) mediante bloques de contenido (`ContentSection`). Se integra en el flujo de venta/MMB. En el código actual es contenido estático montado por el shell como `single-spa`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del sitio de ventas/MMB (single-spa).
- **HTTP**: ninguno en el código actual — MFE presentacional (`App.vue` + `ContentSection.vue`).

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript |
| MFE | **single-spa** (`@skyairline/app-sky-requirements`) |
| Contenido | estático (sin backend) |

---

## Notas especiales

- **Presentacional**: informa requisitos de viaje; si se requiere lógica por ruta, hoy no hay cliente HTTP en el repo. Familia `app-landing-*`/informativos.
