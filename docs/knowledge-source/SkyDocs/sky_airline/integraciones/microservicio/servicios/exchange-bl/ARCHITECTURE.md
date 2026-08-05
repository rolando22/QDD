# exchange-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio del **cambio de vuelo (exchange)**. Busca vuelos alternativos para un
cambio (`air/search`), consulta disponibilidad de asientos y ejecuta la compra del cambio
(exchange-purchase). Es el motor del cambio de vuelo que consume `mmb-exchange` y `chatbot-bl`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `mmb-exchange`, `chatbot-bl` (HTTP `exchange/v1/air/search`, exchange-execute)
- **Llamo a**: exchange-search, exchange-purchase, availability-seats-shopping

---

## Stack
- Node.js + NestJS · Integración Sabre · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/exchange/v1/air/search` | Busca vuelos para el cambio |
| `POST` | `/exchange/execute` | Ejecuta la compra del cambio |

---

## Flujo principal
```mermaid
sequenceDiagram
    participant MX as mmb-exchange
    participant EX as exchange-bl
    participant SAB as Sabre (search/purchase)
    MX->>EX: POST /exchange/v1/air/search
    EX->>SAB: busca vuelos + disponibilidad
    MX->>EX: ejecuta el cambio
    EX->>SAB: exchange-purchase
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Motor del **cambio de vuelo**; par con `register-exchange-bl` (registro/balance). Backend de `mmb-exchange`/`chatbot-bl`. Ver [flujo-mmb.md](../../../../flujos/flujo-mmb.md).
