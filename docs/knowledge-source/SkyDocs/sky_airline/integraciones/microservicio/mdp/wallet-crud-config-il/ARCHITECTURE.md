# wallet-crud-config-il
> Versión: 1.3.0 | Última actualización: 07-07-2026

Microservicio de **configuración del wallet expuesta vía GraphQL**. Es la capa de
integración (IL) que centraliza los parámetros/configuración del wallet y los
sirve mediante un API GraphQL (query/mutation) con un scalar JSON flexible. Los MS
del wallet consultan acá su configuración en runtime en vez de hardcodearla.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consultan**: MS del wallet que necesitan configuración (`wallet-giftcard-ms` vía `MS_CONFIGURATION_URL`, `wallet-skycash-ms`, etc.)
- **No llama a otros MS**: es un store de configuración autocontenido

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | NestJS + **GraphQL** (`@Resolver`, `@Query`, `@Mutation`) |
| Base de datos | MongoDB (Mongoose) |
| Scalar | JSON scalar custom (`jsonScalar`) para valores de config arbitrarios |
| Auth | `@skyairline/lib-auth` |
| Puerto | 4000 |

---

## Estructura principal

```
src/
├── main.ts · app.module.ts
└── configs/
    ├── config.resolver.ts    # GraphQL: queries + mutations de Config
    ├── config.service.ts     # lógica de acceso a la config
    ├── config.model.ts       # modelo Config / ConfigsFind
    └── types/jsonScalar.ts   # scalar JSON (valores arbitrarios)
```

---

## API GraphQL (`config.resolver`)

| Operación | Tipo | Descripción |
|-----------|------|-------------|
| `config(...)` | Query | Obtiene una configuración |
| `configs(...)` (ConfigsFind) | Query | Busca configuraciones |
| Mutations (create/update/…) | Mutation | Crea/actualiza configuraciones |

> Los valores de config se modelan con un **JSON scalar** → flexibilidad para cualquier estructura sin cambiar el schema.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant MS as MS del wallet (giftcard/skycash/...)
    participant CFG as wallet-crud-config-il (GraphQL :4000)
    participant DB as MongoDB

    MS->>CFG: query config(key)
    CFG->>DB: lee configuración
    CFG-->>MS: valor (JSON scalar)
    Note over CFG: backoffice → mutation para actualizar config
```

---

## Setup local

```bash
npm install
npm run start:dev     # GraphQL en :4000
npm test
```

---

## Notas especiales

- **Excepción tecnológica**: uno de los pocos MS con **GraphQL** (el resto del wallet es REST/NestJS).
- IL = Integration Layer: centraliza la config para no dispersarla por los MS.
- Referenciado como `MS_CONFIGURATION_URL` / `configuration-ms` por varios servicios del wallet.
