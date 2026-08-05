# voucher_ms
> Versión: 1.6.1 | Última actualización: 07-07-2026

Microservicio de **vouchers** (implementación en **Express clásico**, dominio
shared). Gestiona vouchers de viaje con una estructura de capas propia
(User Interface / Application Core / Infraestructure). Es una implementación
separada del par NestJS `voucher-ms`/`voucher-bl` — probablemente la versión
original/legacy o de un contexto distinto (nombre con guion bajo).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Dominio**: `integraciones/microservicio/shared`
- **Me consumen**: flujos que operan vouchers (según su API Express)
- **Convive con**: `voucher-ms` / `voucher-bl` (NestJS, en `servicios/`) — no confundir

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | **Express** (no NestJS) |
| Validación | `express-validator` |
| Base de datos | MongoDB (Mongoose) |
| HTTP | Axios |
| Estructura | Clean-ish: `Source/User Interface`, `Source/Application Core`, `Source/Infraestructure` |

---

## Estructura principal

```
Source/
├── User Interface/       # rutas/controllers Express
├── Application Core/      # casos de uso
└── Infraestructure/       # persistencia (Mongoose) e integraciones
Test/
└── ApplicationCore.UnitTest
```

---

## Flujo principal

```
1. Request HTTP (Express) → User Interface
2. express-validator valida la entrada
3. Application Core ejecuta el caso de uso del voucher
4. Infraestructure persiste/consulta (Mongoose)
5. Respuesta al cliente
```

---

## Setup local

```bash
npm install
npm start
npm test
```

---

## Notas especiales

- **Excepción arquitectónica**: Express clásico en vez de NestJS, con carpetas con espacios (`Application Core`, `User Interface`).
- **Duplicidad de dominio**: coexiste con `voucher-ms`/`voucher-bl` (NestJS). Verificar con el equipo cuál es la fuente de verdad vigente para vouchers.
