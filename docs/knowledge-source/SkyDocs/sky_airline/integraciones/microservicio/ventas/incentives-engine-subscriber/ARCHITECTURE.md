# incentives-engine-subscriber
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **suscriptor de incentivos**. Escucha los eventos de replicación de
beneficios corporativos y los aplica en `incentives-engine` (crea/actualiza beneficios y
sus asignaciones). Es el consumer que mantiene sincronizado el catálogo de incentivos
desde el origen corporativo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): `replicate-corp-benefits` (`benefit`, `benefit-assignation`)
- **Llamo a**: `incentives-engine` (create/update benefit + assignation), `corporate-publisher-ms`

---

## Stack
- Node.js + NestJS · RabbitMQ (consumer) · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `create-or-update-benefit` | Aplica el beneficio en incentives-engine |
| `create-or-update-benefit-assignation` | Aplica la asignación |

---

## RabbitMQ (Consume)
| Exchange | Routing Keys | Handler |
|----------|--------------|---------|
| `replicate-corp-benefits` | `benefit`, `benefit-assignation` | mq-procesor |

---

## Flujo principal
```
1. Corporativo publica replicate-corp-benefits
2. create-or-update-benefit(-assignation) → incentives-engine
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Suscriptor que replica **beneficios corporativos** hacia `incentives-engine`. Par del `incentives-engine` (HTTP) documentado.
