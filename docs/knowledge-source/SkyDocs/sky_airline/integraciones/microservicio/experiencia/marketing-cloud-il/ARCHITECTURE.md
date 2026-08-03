# marketing-cloud-il
> Versión: (il) | Última actualización: 07-07-2026

Capa de integración con **Salesforce Marketing Cloud**. Envía comunicaciones y activa
journeys de marketing en Marketing Cloud (emails transaccionales/campañas, customer
journeys). Es el puente de la experiencia del cliente hacia la plataforma de marketing
de Salesforce.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `register-communication-bl`, flujos que notifican/activan journeys (HTTP `v1/send`, `v1/journey`)
- **Llamo a**: Salesforce Marketing Cloud (`marketing-cloud-ms.client`)

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `send-sales-force` | `POST v1/send` | Envía una comunicación a Marketing Cloud |
| `send-journey-salesforce` | `POST v1/journey` | Activa un journey en Marketing Cloud |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/send` | Enviar comunicación |
| `POST` | `/v1/journey` | Activar journey |

---

## Flujo principal
```
1. register-communication-bl → POST /v1/send o /v1/journey
2. envía a Salesforce Marketing Cloud (email/campaña/journey)
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Integra **Salesforce Marketing Cloud** (marketing automation). Backend de los journeys de `register-communication-bl`. Ver [flujo-autenticacion.md](../../../../flujos/flujo-autenticacion.md).
