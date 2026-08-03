# 🚨 SIN CÓDIGO FUENTE LOCAL — REPO NO CLONADO

> Este repositorio **no está clonado** en el workspace (`/sky`): el checkout está vacío o incompleto, así que **no se pudo leer su código**. Por eso la documentación es mínima. Para completarla: clonar el repo y volver a correr `/sky-map-subsystem`.

---

# reservation-order-publisher
> Versión: (varios) | Última actualización: 12-07-2026

**Publisher de órdenes de reserva** (orden). Publica eventos de creación/actualización de órdenes de reserva hacia RabbitMQ para que los suscriptores del ecosistema los procesen. Par del subscriber de dead-letter.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Stack / Notas
- **NestJS** (publisher RabbitMQ). Código productivo en ramas de trabajo (6 archivos en la activa: Dockerfile/changelog/sonar). Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
