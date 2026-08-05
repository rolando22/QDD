# lib-tempo
> Versión: (lib) | Última actualización: 07-07-2026

**Librería de observabilidad/tracing** (Tempo) para los microservicios NestJS. Provee
healthchecks (`live`/`ready`) e integración con Grafana Tempo (trazas distribuidas), para
estandarizar la observabilidad del backend. Es una librería transversal (como
`lib-microservice-core`/`lib-auth`).

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me consumen**: microservicios NestJS que quieren tracing/healthchecks estandarizados
- **Integra**: Grafana **Tempo** (trazas distribuidas)

---

## Stack
- NestJS lib · healthchecks (`/live`, `/ready`) · OpenTelemetry/Tempo

---

## API pública
| Export | Uso |
|--------|-----|
| Healthcheck controller (`live`/`ready`) | Liveness/readiness |
| Tracing (Tempo) | Trazas distribuidas |

---

## Setup local
```bash
npm install && npm run build
```

---

## Notas especiales
- Observabilidad transversal (Tempo). Complementa a `lib-microservice-core` (bootstrap/logger) y `lib-auth` (seguridad). Relacionado con el repo de infra `tempo`.
