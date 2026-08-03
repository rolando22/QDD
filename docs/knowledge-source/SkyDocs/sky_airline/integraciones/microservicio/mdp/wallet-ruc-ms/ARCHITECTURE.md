# wallet-ruc-ms
> Versión: 1.3.0 | Última actualización: 07-07-2026

Microservicio de **validación de RUC** (Registro Único de Contribuyentes de Perú).
Dado un número de RUC, consulta y valida los datos del contribuyente contra un
proveedor externo (apiperu.dev / SUNAT), para su uso en facturación y compras
corporativas peruanas dentro del wallet.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de facturación/checkout que requieren validar RUC (HTTP `ruc/:rucNumber`)
- **Llamo a**: apiperu.dev (proveedor de datos SUNAT)
- **Server QA**: `https://wallet-ruc-ms-qa.skyairline.com/`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Puerto contenedor: 3000

> El `package.json` conserva el nombre de plantilla `ms-arquitecturabase-nestjs`.

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `validator-ruc` | `GET ruc/:rucNumber` | Valida el RUC y devuelve los datos del contribuyente |

---

## HTTP API

**Base path**: `/ruc`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/ruc/:rucNumber` | Validar y obtener datos del RUC |

---

## Dependencias externas (HTTP)

| Servicio | Config key | Valor QA | Uso |
|----------|-----------|----------|-----|
| apiperu.dev | `APISPERU_URL` | `https://apiperu.dev/api` | Consulta de datos del contribuyente (SUNAT) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as Facturación / checkout (Perú)
    participant RUC as wallet-ruc-ms
    participant API as apiperu.dev (SUNAT)

    FE->>RUC: GET /ruc/:rucNumber
    RUC->>API: consulta datos del RUC
    API-->>RUC: razón social / estado / dirección
    RUC-->>FE: datos validados del contribuyente
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-ruc-ms.yml`

---

## Notas especiales

- Servicio pequeño y específico de **Perú** (RUC/SUNAT); complementa a `wallet-sernac-ms` (Chile) en el cumplimiento fiscal/regulatorio por país.
