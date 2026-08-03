# wallet-banco-estado-ms
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microservicio de **integración con BancoEstado** (banco estatal de Chile). Prepara
el payload y crea la orden de pago, y genera/renderiza el documento (PDF) del
comprobante de pago. Aísla al wallet de esta pasarela bancaria chilena.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: checkout/wallet (HTTP `banco-estado/*`)
- **Llamo a**: BancoEstado (API de pago)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Generación de PDF (comprobante)
- Puerto contenedor: 3000

> El `package.json` conserva el nombre de plantilla `ms-arquitecturabase-nestjs`.

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `prepare-payload` | (interno) | Arma el payload de pago para BancoEstado |
| `create-payment` | `POST banco-estado/create/order` | Crea la orden de pago |
| `download-pdf` | `POST banco-estado/download` · `POST banco-estado/render/view` | Genera/descarga el comprobante PDF |

---

## HTTP API

**Base path**: `/banco-estado`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/banco-estado/create/order` | Crear orden de pago |
| `POST` | `/banco-estado/download` | Descargar comprobante (PDF) |
| `POST` | `/banco-estado/render/view` | Renderizar vista del comprobante |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet (Chile)
    participant BE as wallet-banco-estado-ms
    participant B as BancoEstado

    CO->>BE: POST /banco-estado/create/order
    BE->>BE: prepare-payload
    BE->>B: crea orden de pago
    B-->>CO: instrucciones de pago
    CO->>BE: POST /banco-estado/download (comprobante PDF)
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-banco-estado-ms.yml`

---

## Notas especiales

- Pasarela **bancaria estatal de Chile**; junto a `wallet-banco-chile-ms`, `wallet-webpay-ms` y `wallet-etpay-ms` cubre los medios de pago locales chilenos.
- Genera el comprobante de pago en PDF (endpoints `download` / `render/view`).
