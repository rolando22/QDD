# servicemanagement-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **gestión de servicio/CRM externo**. Integra Sky con plataformas de
atención/CRM de terceros: crea tickets en **Keepcon** (moderación/atención en redes)
y deals en **HubSpot** (CRM). Es el puente hacia herramientas externas de gestión de
relación con el cliente.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de atención/marketing (HTTP `keepcon/ticket`, `hubspot/deal`)
- **Llamo a**: Keepcon (`keepcon.client`), HubSpot (`hubspot.client`), `servicios-ticket-mapping-bl`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colección `featureFlags`
- Auth: `@skyairline/lib-auth`
- Feature flags: colección `featureFlags`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `create-keepcon-ticket` | `POST keepcon/ticket` | Crea ticket en Keepcon |
| `create-hubspot-deal` | `POST hubspot/deal` | Crea deal en HubSpot |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/keepcon/ticket` | Crear ticket Keepcon |
| `POST` | `/hubspot/deal` | Crear deal HubSpot |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Keepcon | `keepcon.client` | Tickets de atención/redes |
| HubSpot | `hubspot.client` | Deals (CRM) |
| `servicios-ticket-mapping-bl` | `servicios-ticket-mapping-bl.client` | Mapeo de tickets |

---

## Flujo principal

```
1. Atención/marketing → POST /keepcon/ticket o /hubspot/deal
2. servicemanagement-ms → mapea (servicios-ticket-mapping-bl si aplica)
3. crea el ticket/deal en la plataforma externa (Keepcon/HubSpot)
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

---

## Notas especiales

- Integra **CRM/atención externos** (Keepcon = moderación/redes, HubSpot = CRM). Complementa la integración Salesforce del pipeline de tickets.
