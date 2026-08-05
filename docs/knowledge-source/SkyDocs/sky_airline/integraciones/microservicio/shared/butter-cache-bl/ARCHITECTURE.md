# butter-cache-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **caché de ButterCMS**. Cachea las páginas/contenido de ButterCMS (`v1/page`) para servir el contenido dinámico del sitio (banners, textos, feature flags) sin pegarle a ButterCMS en cada request. Conserva algo de scaffold de plantilla.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: frontends/shell que consumen contenido Butter (HTTP `v1/page`)
- **Cachea**: ButterCMS

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `butter` | Sirve la página Butter cacheada |
| `get-user` / `user-created` | Scaffold de plantilla |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Caché de **ButterCMS**; complementa a `util-butter-cms` (frontend) y la config global del shell `retail`.
