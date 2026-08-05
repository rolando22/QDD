# arquitecturabase-singlenestjs-ms
> Versión: 1.0.0 (plantilla, "ms-arquitecturabase-nestjs") | Última actualización: 14-07-2026

**Plantilla / quickstart de referencia** para **microservicios NestJS con API HTTP** en Sky (variante "single MS"). No es un servicio productivo: es el scaffold del que parten los microservicios NestJS con controllers HTTP (p. ej. `add-services-ms`, `acepta-integration-ms`, `aircraft-type-ms`, `adjust-fares-shop`). Define la **Clean Architecture** de NestJS con `user-interface/controllers`, `application-core` e `infraestructure`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Rol**: plantilla base (quickstart). Se **copia** como punto de partida de nuevos MS NestJS HTTP.
- **No tiene** lógica de negocio propia; incluye un `fetch-user` de ejemplo y un controller stub.

---

---

## Stack

- Runtime: **Node.js + NestJS 7**
- Base de datos: **MongoDB** (Mongoose 5)
- Arquitectura: **Clean Architecture** con capa HTTP

---

## Estructura de referencia

```
src/microservice/
├── user-interface/
│   └── controllers/    # endpoints HTTP (@Controller)
├── application-core/
│   └── fetch-user/     # caso de uso de ejemplo
└── infraestructure/
    ├── configuration/
    └── microservice-clients/   # clientes a otros servicios
```

Convención que replican los MS NestJS HTTP: entrada por `user-interface/controllers`, casos de uso en `application-core`, integraciones en `infraestructure`.

---

## Cómo usar

```bash
npm install
npm run start:dev
# Agregar controllers en user-interface/controllers + interactors en application-core
```

---

## Notas especiales

- **Referencia arquitectónica, no runtime**: variante con **API HTTP** (frente a `arquitecturabase-nestjs-job` orientado a cron). Los MS derivados suelen conservar el `name` `ms-arquitecturabase-nestjs`.
- **NestJS 7** (versión de la plantilla) → arrastrada por los derivados; candidata a actualización.
- Convive con `arquitecturabase-nestjs-job`, `arquitectura-base-nodejs`, `arquitecturabase-application`.
