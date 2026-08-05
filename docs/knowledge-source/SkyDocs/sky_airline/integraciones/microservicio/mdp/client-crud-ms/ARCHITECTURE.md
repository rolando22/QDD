# client-crud-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **CRUD de clientes** (capa de datos del dominio wallet). Persiste y expone la entidad cliente; es el backend de datos de `client-bl`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `client-bl`
- **Persisto**: clientes en MongoDB

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
_Capa de datos (CRUD de clientes); sin lógica de negocio propia._

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Capa **MS** (datos) del par con `client-bl`.
