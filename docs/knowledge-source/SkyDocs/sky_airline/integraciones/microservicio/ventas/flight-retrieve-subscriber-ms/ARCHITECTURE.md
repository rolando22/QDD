# flight-retrieve-subscriber-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **suscriptor de recuperación de vuelos**. Consume los eventos de vuelos/
itinerarios y los delega en `flight-retrieve-bl` para refrescar la caché del calendario de
ofertas. Es el consumer que mantiene actualizada la data de `flight-retrieve-bl`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): eventos de vuelos/itinerarios
- **Llamo a**: `flight-retrieve-bl`

---

## Stack
- Node.js + NestJS · RabbitMQ (consumer) · Puerto 3000

---

## Flujo principal
```
1. Evento de vuelo/itinerario (RabbitMQ)
2. delega en flight-retrieve-bl (refresca caché de ofertas)
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Consumer par de `flight-retrieve-bl`; mantiene al día el calendario de ofertas.
