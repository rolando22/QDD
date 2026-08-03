# app-landing-refunds
> Versión: 0.0.1 | Última actualización: 14-07-2026

Microfrontend **landing (informativo) de devoluciones/refunds** de Sky. Página presentacional que explica el proceso de devolución al cliente mediante bloques de contenido (secciones, alertas). No consume backend: es contenido estático montado por el shell como `single-spa` (el trámite real de refund vive en las BL/flujos de devoluciones).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del sitio (single-spa).
- **HTTP**: ninguno — MFE presentacional (`App.vue` + componentes `Content*`).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript |
| MFE | **single-spa** (`@skyairline/app-landing-refunds`) |
| Contenido | estático (sin backend) |

---

## Estructura principal

```
src/
├── App.vue, main.ts
└── components/    # ContentSection, ContentAlert
```

---

## Notas especiales

- **Presentacional**: informa sobre devoluciones; usa los bloques `Content*` (patrón compartido con otras landings). Precisa el "autoservicio de solicitud" del doc previo.
- Familia `app-landing-*` (versión temprana `0.0.1`).
