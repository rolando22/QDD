# corporate-subscriber-billing
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **suscriptor de facturación corporativa**. Consume los eventos de factura (`register-invoice`) del canal B2B y procesa la facturación. Es el consumer de facturación del corporativo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): `register-invoice`

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
_Suscriptor puro (sin HTTP): consume `register-invoice` y procesa la facturación._

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Consumer de **facturación B2B**; complementa a `financial-cron-jobs` y `corp-payments-conciliations-bl`.
