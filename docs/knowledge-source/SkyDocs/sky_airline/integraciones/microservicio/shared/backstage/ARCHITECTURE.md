# backstage
> Versión: Backstage (@backstage/cli 0.34, Node 20/22) | Última actualización: 14-07-2026

**Portal de desarrollador interno (IDP)** de Sky, construido sobre **Backstage** (framework open source de Spotify). Centraliza el **catálogo de servicios** (componentes, APIs, sistemas y sus owners) mediante `catalog-info.yaml`, provee **software templates** para scaffolding de nuevos repos, y aloja plugins y documentación técnica (TechDocs) del ecosistema. Es infraestructura de plataforma/DevEx, no un servicio de negocio.

> Framework de terceros (Backstage) — scaffold estándar (`packages/app`, `packages/backend`, `plugins`).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por**: equipos de desarrollo de Sky (catálogo de servicios, ownership, docs, scaffolding).
- **Fuentes**: `catalog-info.yaml` de los repos (registra componentes/APIs); integraciones GitLab/GitHub, auth, TechDocs por config (`app-config*.yaml`).
- **No es parte del runtime de negocio**: es una app de plataforma.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | **Backstage** (Spotify) — `@backstage/cli` 0.34 |
| Runtime | Node 20/22, monorepo Yarn |
| Frontend | `packages/app` (React, Backstage theme) |
| Backend | `packages/backend` (plugins de catálogo, scaffolder, techdocs, auth) |
| Extensiones | `plugins/` (plugins propios), `examples/template` (software templates) |
| Config | `app-config.yaml` / `.local.yaml` / `.production.yaml` |

---

## Estructura principal

```
packages/
├── app/        # frontend Backstage (React)
└── backend/    # backend (catalog, scaffolder, techdocs, auth)
plugins/        # plugins propios
examples/
├── template/          # software template de scaffolding
└── catalog-info.yaml  # entidades de ejemplo
catalog-info.yaml      # registro del propio Backstage
app-config*.yaml       # configuración por entorno
```

---

## Notas especiales

- **Framework de terceros**: mantener alineado con el upstream de Backstage; no aplican aquí las convenciones internas de MS.
- **Catálogo central**: el valor está en los `catalog-info.yaml` distribuidos por los repos — es el índice "vivo" de servicios/owners, complementario a `fuente_conocimiento`.
- Infra de plataforma/DevEx (aunque el índice lo ubique en `shared`).
