# skywise-fuel-extractor-job
> Versión: 1.0.0 | Última actualización: 07-07-2026

**Job extractor de datos de combustible desde Skywise.** Cron que consulta
periódicamente la plataforma Skywise (analytics de operaciones de Airbus) para
extraer la información de combustible/asientos por vuelo y persistirla, alimentando
los cálculos operacionales/comerciales del negocio.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Corre como job** (cron): extrae y persiste
- **Llamo a**: Skywise (`skywise.client`), config (`config.client`)

---

## Stack

- Runtime: Node.js + NestJS + `@nestjs/schedule` (cron)
- Base de datos: MongoDB (Mongoose)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Cron Jobs

| Interactor | Schedule | Descripción |
|-----------|----------|-------------|
| `create-fuel-seats` | `EVERY_HOUR_FROM_NOON_TO_MIDNIGHT_ON_MONDAY_THROUGH_FRIDAY` | Extrae fuel/seats de Skywise y persiste |
| `query-fuel-seats` | (consulta) | Consulta los datos extraídos |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Skywise (Airbus) | `skywise.client` | Datos de combustible/asientos por vuelo |
| Config | `config.client` | Configuración de la extracción |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CRON as Scheduler
    participant FX as skywise-fuel-extractor-job
    participant SW as Skywise (Airbus)
    participant DB as MongoDB

    CRON->>FX: cada hora (12-24h, L-V) → create-fuel-seats
    FX->>SW: consulta fuel/seats por vuelo
    SW-->>FX: datos
    FX->>DB: persiste fuel-seats
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

---

## Notas especiales

- Integra con **Skywise** (plataforma de analytics operacional de Airbus).
- Schedule acotado a horario operativo (mediodía a medianoche, lunes a viernes).
