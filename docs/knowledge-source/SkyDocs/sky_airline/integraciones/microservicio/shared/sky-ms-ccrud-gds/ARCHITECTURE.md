# sky-ms-ccrud-gds
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **CRUD del GDS** (variante extendida) — capa de datos del canal de
agencias/distribución. Express (no NestJS). Similar a `sky-ms-gds` pero con más
entidades: agencias, ancillaries, comisiones y **pagos de comisión**
(commission-payment), facturación, reglas de conexión y dashboards.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consultan**: portal/backoffice de agencias y canal GDS
- **Dominio**: `shared`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | **Express** (no NestJS) |
| Base de datos | MongoDB (Mongoose) |

---

## Entidades / controllers (CRUD)

| Área | Controllers |
|------|-------------|
| Agencias | `agency-controller` |
| Ancillaries | `ancillary-controller` |
| Comisiones | `commission-controller`, `commission-payment-controller` |
| Facturación | `billing-controller` |
| Reglas de conexión | `connection-rules-controller` |
| Dashboard | `dashboard-controller` |

Rutas: `agency`, `ancillary`, `billing`, `commission`, `commission-payment`, ...

---

## Flujo principal

```mermaid
sequenceDiagram
    participant AG as Portal agencias / GDS
    participant GDS as sky-ms-ccrud-gds (Express)
    participant DB as MongoDB

    AG->>GDS: CRUD agency / ancillary / commission-payment / billing
    GDS->>DB: persiste/consulta
```

---

## Setup local

```bash
npm install
npm start
```

---

## Notas especiales

- Express clásico. Añade **pagos de comisión** y **ancillaries** respecto de `sky-ms-gds`.
- Nombre con doble "c" (`ccrud`) — posible typo consolidado. Verificar con el equipo la relación exacta con `sky-ms-gds` (duplicidad/sucesor).
