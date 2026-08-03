# app-landing-ancillaries
> Versión: 1.0.2 | Última actualización: 14-07-2026

Microfrontend **landing (informativo) de servicios adicionales (ancillaries)** de Sky. Página presentacional que explica los ancillaries (equipaje, asientos, etc.) mediante bloques de contenido reutilizables (secciones, cards, tablas, imágenes, video, alertas). No consume backend: es contenido estático montado por el shell como `single-spa`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del sitio (single-spa).
- **HTTP**: ninguno — MFE presentacional.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript |
| MFE | **single-spa** (`@skyairline/app-landing-ancillaries`) |
| Contenido | estático (sin backend) |

---

## Estructura principal

```
src/
├── App.vue, main.ts
└── components/    # ContentSection, ContentCard, ContentTable, ContentImage, ContentVideo, ContentAlert
```

Los componentes `Content*` son bloques reutilizables de contenido que arman la landing.

---

## Notas especiales

- **Presentacional puro**: sin llamadas a servicios; contenido informativo de ancillaries. Familia `app-landing-*`.
- Sistema de **bloques de contenido** (`Content*`) reutilizable entre landings.
