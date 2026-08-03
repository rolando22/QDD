# app-devoluciones-tasas-de-embarque
> Versión: 1.0.0 | Última actualización: 14-07-2026

Microfrontend **informativo de la devolución de tasas de embarque** (boarding fees de tramos no volados) de Sky. Página presentacional que explica el beneficio/proceso de devolución de tasas mediante tarjetas de contenido. No consume backend directamente: es contenido estático montado por el shell como `single-spa` (la gestión real del refund vive en el flujo/BL de devoluciones).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del sitio (single-spa), dominio MDP.
- **HTTP**: ninguno en el código actual — MFE presentacional (`App.vue` + `CardItems.vue`).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript |
| MFE | **single-spa** (`@skyairline/app-devoluciones-tasas-de-embarque`) |
| Contenido | estático (sin backend) |

---

## Estructura principal

```
src/
├── App.vue, main.ts
└── components/CardItems.vue
```

---

## Notas especiales

- **Presentacional**: informa sobre la devolución de tasas de embarque; el trámite/ejecución del refund lo hacen las BL de devoluciones. Precisa el "autoservicio para solicitar" del doc previo.
- Familia de landings del dominio MDP/devoluciones.
