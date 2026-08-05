# refund-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **devoluciones** (implementación en **Express**, no NestJS). Es una
pieza del dominio de refunds del área servicios — capa de datos/API de devoluciones
construida con el stack Express clásico, distinta de los BL/MS NestJS del mismo
dominio.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Dominio**: `integraciones/microservicio/servicios` (devoluciones)
- **Me consultan**: flujos de devolución que usan esta implementación

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | **Express** (no NestJS) — `controllers/`, `routes/` |
| Base de datos | MongoDB (Mongoose) |

---

## Propósito

> "Refund Micro Service" (README) — capa de datos/API de devoluciones (Express).

---

## Flujo principal

```
1. Flujo de devolución → API Express de refund-ms
2. CRUD/consulta de devoluciones
3. Persiste en MongoDB
```

---

## Setup local

```bash
npm install
npm start
```

---

## Notas especiales

- **Excepción arquitectónica** (Express) dentro del cluster de refunds NestJS (`refund-bl`, `refund-rule-*`, `refund-payment-bl`, etc.). Verificar con el equipo si es legacy o sigue vigente.
- El dominio de devoluciones tiene **muchas piezas** (ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md)); esta es la variante Express.
