# document-manager-subscriber
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **suscriptor de gestión de documentos**. Consume los eventos de creación de
documento y dispara la generación/envío (comprobantes desde Sabre). Es el "lado consumer" del
pipeline de documentos de orden.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): eventos de `document-manager-publisher`
- **Llamo a**: Sabre (`send-receipts-sabre.client`)

---

## Stack
- Node.js + NestJS · RabbitMQ (consumer) · Puerto 3000

---

## Flujo principal
```
1. document-manager-publisher publica creación de documento
2. subscriber consume → genera/envía (comprobante Sabre)
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Consumer del pipeline de documentos; par con `document-manager-publisher`. Conserva scaffold (`jsonplaceholder.client`).
