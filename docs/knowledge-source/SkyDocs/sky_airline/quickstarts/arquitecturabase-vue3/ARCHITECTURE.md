# arquitecturabase-vue3
> Versión: 0.0.0 (plantilla) | Última actualización: 14-07-2026

**Plantilla / quickstart de referencia** para SPAs/MFEs **Vue 3 + TypeScript + Vite** en Sky. No es una app productiva: es el scaffold del que parten los frontends Vue 3 del ecosistema (p. ej. `app-skyin-routers`). Define una arquitectura por capas (adapters / services / modules) con Pinia y vue-router, e incluye un módulo de ejemplo (`pokemon`) que muestra el patrón end-to-end.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Rol**: plantilla base (quickstart). Se **copia** como punto de partida de nuevas apps/MFEs Vue 3.
- **No tiene** lógica de negocio propia; el módulo `pokemon` es un ejemplo de referencia.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | **Vue 3** + Composition API |
| Lenguaje | TypeScript |
| Bundler | **Vite** (`vue-tsc --noEmit && vite build`) |
| Estado | **Pinia** 2 |
| Router | vue-router 4 |
| HTTP | Axios |

---

## Estructura de referencia

```
src/
├── modules/            # features por dominio (ej: pokemon) — vistas + lógica
├── services/
│   └── api/            # clientes HTTP (Axios)
├── adapters/           # adaptadores (mapea respuestas externas a modelos)
├── models/             # tipos/entidades
├── composables/        # hooks reutilizables
├── common/             # components/views compartidos
├── layouts/ · router/ · assets/
```

Convención que replican las apps Vue 3 derivadas: features en `modules`, integraciones en `services/api`, mapeo en `adapters`, tipos en `models`.

---

## Cómo usar

```bash
npm install
npm run dev       # vite
npm run build     # vue-tsc + vite build
```

---

## Notas especiales

- **Referencia arquitectónica, no runtime**: base moderna (Vue 3 + Vite + Pinia) frente a la mayoría de MFEs Vue 2 del ecosistema.
- El módulo `pokemon` es **ejemplo** — eliminar al derivar.
- Convive con `arquitecturabase-portal-shell-vuejs` (shell single-spa), `arquitectura-base-nodejs`, `arquitecturabase-nestjs-job`.
