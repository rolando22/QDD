# public-market-entity-validation
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **validación de entidad del Mercado Público**. Valida que una entidad
(empresa/organismo estatal) sea válida y esté habilitada para comprar en el canal,
consultando la gestión de negocio. Es el control de elegibilidad del comprador estatal.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: login/checkout del mercado público (HTTP `entity/validate`)
- **Llamo a**: `business-management`

---

## Stack

- Runtime: Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `entity-validate` | `POST entity/validate` | Valida la entidad/organismo |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/entity/validate` | Validar entidad |

---

## Flujo principal

```
1. Login/checkout PM → POST /entity/validate
2. business-management → confirma habilitación
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Control de **elegibilidad** del comprador estatal (empresa/organismo). Ver [flujo-corporativo.md](../../../../../flujos/flujo-corporativo.md).
