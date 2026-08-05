# payment-authorization-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **autorización de pago (tokens de acceso)**. Genera y decodifica los
access tokens que autorizan las operaciones de pago entre servicios (token manager).
Es el guardián de la autorización del dominio pagos: emite el token que habilita cobrar/
confirmar un pago.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `public-market-oc`, flujos de pago que requieren autorización (HTTP `access_token`)

---

## Stack

- Runtime: Node.js + NestJS · Auth `@skyairline/lib-auth`, `@nestjs/jwt` · Puerto 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `generate-access-token` | `POST access_token` | Genera el token de autorización de pago |
| `decode-access-token` | `GET access_token/decode` | Decodifica/valida el token |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/access_token` | Generar token |
| `GET`  | `/access_token/decode` | Decodificar token |

---

## Flujo principal

```
1. Flujo de pago → POST /access_token (autorización)
2. genera el token; el pago se ejecuta con él
3. GET /access_token/decode valida en el consumidor
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Emite la **autorización** que habilita cobrar/confirmar pagos. Referenciado por `public-market-oc` (get-payment-authorization). Ver [flujo-pago-wallet.md](../../../../flujos/flujo-pago-wallet.md).
