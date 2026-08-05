# app-landing-services-shop
> Versión: 1.0.2 (`@skyairline/app-services-shop`) | Última actualización: 14-07-2026

Microfrontend **landing (informativo) de la tienda de servicios adicionales (ancillaries)** de Sky. Página presentacional que promociona y explica la tienda de servicios mediante bloques de contenido reutilizables (secciones, tablas, alertas). No consume backend: es contenido estático montado por el shell como `single-spa`.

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
| MFE | **single-spa** (`@skyairline/app-services-shop`) |
| Contenido | estático (sin backend) |

---

## Estructura principal

```
src/
├── App.vue, main.ts
└── components/    # ContentSection, ContentTable, ContentAlert
```

---

## Notas especiales

- **Presentacional puro**: sin llamadas a servicios; usa el mismo sistema de **bloques `Content*`** que `app-landing-ancillaries`. Familia `app-landing-*`.
- La compra real de servicios vive en los shops/MS de ancillaries (`add-services-*`, pricing).
