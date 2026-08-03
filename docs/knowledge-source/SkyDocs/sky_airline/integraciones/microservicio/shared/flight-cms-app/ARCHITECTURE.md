# flight-cms-app
> Versión: (payload-cms) | Última actualización: 07-07-2026

**CMS de administración de datos de vuelos** (aerolíneas/rutas), construido con **Payload
CMS** sobre Next.js + MongoDB (mismo stack que `is-cms-app`). Permite administrar el
catálogo de aerolíneas y datos relacionados desde un panel, con auth por Users. Es un
stack atípico (Payload/Next, no NestJS).

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Panel admin**: equipos internos que gestionan datos de aerolíneas/vuelos
- **Expone**: REST/GraphQL de Payload para consumidores

---

## Stack
| Componente | Tecnología |
|------------|-----------|
| Framework | Next.js + Payload CMS |
| Base de datos | MongoDB (`@payloadcms/db-mongodb`) |
| Auth | Payload Users |

---

## Colecciones Payload
| Colección | Rol |
|-----------|-----|
| `Users` | Usuarios admin del CMS |
| `Airlines` | Catálogo de aerolíneas |

---

## Flujo principal
```
1. Admin entra al panel Payload (/admin)
2. Gestiona Airlines (y datos relacionados)
3. Consumidores leen vía REST/GraphQL de Payload
```

---

## Setup local
```bash
npm install && npm run dev
```

---

## Notas especiales
- **Stack atípico** (Payload CMS + Next.js), como `is-cms-app`. Administración de datos maestros de aerolíneas/vuelos.
