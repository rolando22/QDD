# flight-status-extractor-ms
> Versión: (job) | Última actualización: 07-07-2026

**Job extractor de estado de vuelos.** Cron que extrae periódicamente el estado de los
vuelos desde la fuente operacional (`flights-ms`) y lo publica/actualiza para que
`flights-status-ms`/`-bl` respondan al instante. Mantiene el estado de vuelos al día.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Corre como job** (cron) · **Llamo a**: `flights-ms` · **Publico**: estado de vuelos (`flights.status.emiter`)

---

## Stack
- Node.js + NestJS + cron · RabbitMQ · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `flights-status-extractor` | Extrae y publica el estado de los vuelos |

---

## Flujo principal
```
1. Scheduler → flights-status-extractor
2. flights-ms → estado; publica flights.status
3. flights-status-ms sirve el estado al canal
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Refresca el estado de vuelos que consumen `flights-status-ms`/`-bl`. Relacionado con `pdc-extractor-ms` (movimientos).
