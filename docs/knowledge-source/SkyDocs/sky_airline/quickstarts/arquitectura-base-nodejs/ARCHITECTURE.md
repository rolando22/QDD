# arquitectura-base-nodejs
> Versión: 1.0.0 (plantilla) | Última actualización: 14-07-2026

**Plantilla / quickstart de referencia** para microservicios Node.js con **Express y arquitectura hexagonal (Clean Architecture)** en Sky. No es un servicio productivo: es el scaffold del que derivan los `*_ms`/`*_bl` Express del ecosistema (p. ej. `pricing_bl`, `events_ms`, `datastream_ms`, gateways). Define la separación de capas (Application Core / Infraestructure / User Interface), la conexión a MongoDB y el patrón de integración con el **Events Bus RabbitMQ** (publisher + subscriptions) y REST.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Rol**: plantilla base (quickstart). Se **copia** como punto de partida de nuevos microservicios Express hexagonales.
- **No tiene** dependencias de negocio propias; trae stubs/ejemplos de REST, Events Bus (subscriber) y persistencia Mongo.

---

---

## Stack

- Runtime: **Node.js + Express 4**, transpilado con **Babel** (`babel Source -d dist`, `babel-node Source/main.js`)
- Mensajería: **amqplib** (Events Bus — publisher + subscriptions)
- Base de datos: **MongoDB** (Mongoose 5)
- Validación: express-validator

---

## Estructura de referencia (hexagonal)

```
Source/
├── Application Core/
│   ├── Boundaries/       # puertos (interfaces de entrada/salida)
│   ├── Domain/           # entidades y reglas de negocio
│   └── Use Cases/        # interactors (casos de uso)
├── Infraestructure/
│   ├── Persistence/      # MongoDB (gateways + models)
│   └── Services/         # clientes a otros servicios (REST/SOAP)
├── User Interface/
│   ├── REST API/         # controllers, routes, middleware
│   ├── Events Bus/       # subscriber.js (consumo RabbitMQ)
│   └── Subscriptions/    # suscripciones a eventos
├── Config/               # configuración por entorno
├── Utils/                # helpers y componentes compartidos
└── main.js               # bootstrap
```

Esta es la convención de capas que replican los microservicios Express del ecosistema: la lógica vive en `Application Core/Use Cases`, las integraciones en `Infraestructure/Services`, y las entradas (HTTP y eventos) en `User Interface`.

---

## Cómo usar

```bash
# Clonar como base de un nuevo MS Express hexagonal
npm install
npm run start      # babel-node Source/main.js
npm run build      # transpila Source -> dist
```

---

## Notas especiales

- **Referencia arquitectónica, no runtime**: los ARCHITECTURE.md de los MS derivados deberían apuntar a esta plantilla al explicar su estructura `Application Core / Infraestructure / User Interface`.
- Trae de fábrica el patrón **REST + Events Bus (RabbitMQ) + Mongo**, por eso los servicios derivados suelen exponer los tres.
- Convive con otras plantillas: `arquitectura-base-nestjs-*` (NestJS), `arquitectura-base-application`, bases de frontend (`arquitecturabase-vue3`, `arquitecturabase-portal-shell-vuejs`).
