# 🚨 SIN CÓDIGO FUENTE LOCAL — REPO NO CLONADO

> Este repositorio **no está clonado** en el workspace (`/sky`): el checkout está vacío o incompleto, así que **no se pudo leer su código**. Por eso la documentación es mínima. Para completarla: clonar el repo y volver a correr `/sky-map-subsystem`.

---

# reservation-order-dead-letter-subscriber
> Versión: (varios) | Última actualización: 12-07-2026

**Subscriber de dead-letter de órdenes de reserva** (ventas). Consume la cola de **dead-letter** de las órdenes de reserva (mensajes que fallaron el procesamiento normal) para reintentar o registrar el fallo. Par de `reservation-order-publisher`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Stack / Notas
- **NestJS** (subscriber RabbitMQ dead-letter). Patrón DLQ. Código en ramas de trabajo. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
