# sky-ms-gds
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **GDS** (Global Distribution System) — la capa de datos del negocio de
**agencias/distribución**. Construido en **Express** (no NestJS). Administra
agencias, reservas del canal GDS, comisiones, facturación (billing), reglas de
conexión y dashboards. Es la base de datos-con-API del canal de distribución vía
agencias.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consultan**: el portal/backoffice de agencias y el canal GDS
- **Dominio**: `shared` (distribución/agencias)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | **Express** (no NestJS) — `controllers/`, `routes/`, `models/` |
| Base de datos | MongoDB (Mongoose) |

---

## Entidades / controllers (CRUD)

| Área | Controllers |
|------|-------------|
| Agencias | `agency-controller` |
| Reservas GDS | `booking-controller` |
| Comisiones | `commission-controller` |
| Facturación | `billing-controller` |
| Reglas de conexión | `connection-rule-controller` |
| Archivos / dashboard | `file-controller`, `dashboard-controller` |

Rutas en `routes/`: `agency`, `billing`, `booking`, `commission`, `connection-rule`, ...

---

## Flujo principal

```mermaid
sequenceDiagram
    participant AG as Portal agencias / GDS
    participant GDS as sky-ms-gds (Express)
    participant DB as MongoDB

    AG->>GDS: CRUD sobre agency / booking / commission / billing
    GDS->>DB: persiste/consulta
    GDS-->>AG: datos del canal GDS
```

---

## Setup local

```bash
npm install
npm start
```

---

## Notas especiales

- **Excepción arquitectónica**: Express clásico (como `sky-ms-crud-wallet`). Es la capa de persistencia del canal de agencias/GDS.
- Convive con `sky-ms-ccrud-gds` (otra variante GDS con ancillary/commission-payment) — verificar cuál es la vigente.
