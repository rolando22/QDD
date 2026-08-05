# public-market-audits
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **auditoría del Mercado Público**. Registra los eventos de auditoría
del canal estatal (quién hizo qué y cuándo) en una bitácora central. Es la trazabilidad
transversal del canal, requisito de cumplimiento en compras públicas.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: todos los MS del mercado público que auditan (HTTP `v1/audits`)
- **Persisto**: colección `public_market_audits`

---

## Stack

- Runtime: Node.js + NestJS · MongoDB (Mongoose) — `public_market_audits` · Puerto 3000

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/audits` | Registrar evento de auditoría |

---

## Flujo principal

```
1. Cualquier MS PM → POST /v1/audits (evento)
2. Persiste en public_market_audits
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Bitácora **central de auditoría** del canal estatal (cumplimiento). Consumida por `public-market-user-auth`, `-oc`, `-business`, etc. Ver [flujo-corporativo.md](../../../../../flujos/flujo-corporativo.md).
