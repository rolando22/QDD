# dynamic-bundles-deployment-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **reglas de despliegue de bundles dinámicos**. Administra las reglas que
determinan qué bundles (paquetes de servicios) se despliegan/ofrecen en cada contexto (ruta,
mercado, etc.). Es el backend de `app-dynamic-bundles-deployment-module`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `app-dynamic-bundles-deployment-module` (HTTP `bundles-deployment-rule`)

---

## Stack
- Node.js + NestJS · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `get-rules` / `create-rules` / `edit-rules` / `delete-rules` | CRUD de reglas de despliegue de bundles |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST/PUT` | `/bundles-deployment-rule` | Gestión de reglas de bundles |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Backend de `app-dynamic-bundles-deployment-module`. Define qué bundles se ofrecen; complementa a `pricing-bundles-bl` (precio). Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
