# skyops-md-crew-module
> Versión: 1.1.8 | Última actualización: 14-07-2026

Microfrontend de **datos maestros de Tripulación (Crew)** del backoffice operacional **SkyOps**. Permite consultar la tripulación y sus **posiciones** (roles a bordo) provenientes del sistema **PDC**, y administrar el **peso base de pasajeros (pax base weight)** que alimenta el cálculo de peso y balance. Es un módulo `single-spa` montado en el shell de SkyOps.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell/root-config de **SkyOps** (single-spa). `baseURL` + `X-API-Key` inyectadas.
- **Yo llamo (HTTP)** (`crew.requests.ts`):
  - `/v1/crew/find`, `/v1/pdc/crewmember` — tripulantes (maestro PDC)
  - `/v1/crewposition/find`, `/v1/pdc/crewpos` — posiciones de crew (maestro PDC)
  - `/v1/paxbaseweight/find`, `/create`, `/update`, `/delete` — peso base de pasajeros (W&B)
- **Relacionado con**: `pdc-extractor-job` (fuente de crewmember/crewpos), `skyops-md-weightbalance-module` (usa el pax base weight).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| MFE | **single-spa** (`@skyairline/skyops-md-crew-module`, publicable) |
| HTTP | Axios — cliente compartido (baseURL + `X-API-Key` inyectados) |

---

## Endpoints consumidos

| Endpoint | Uso |
|----------|-----|
| `POST /v1/crew/find` · `/v1/pdc/crewmember` | Tripulantes (maestro / PDC) |
| `POST /v1/crewposition/find` · `/v1/pdc/crewpos` | Posiciones de crew (maestro / PDC) |
| `POST /v1/paxbaseweight/find` · `/create` · `/update` · `/delete` | ABM peso base de pasajeros (W&B) |

---

## Flujo principal

```
1. El shell de SkyOps monta el MFE (baseURL + X-API-Key)
2. Consulta tripulantes y posiciones (/v1/crew/find, /v1/pdc/crewmember, /v1/crewposition/find)
3. Administra el peso base de pasajeros (/v1/paxbaseweight/*) que usa weight & balance
```

---

## Notas especiales

- **Doble alcance**: además de crew/crewpos (que vienen de PDC), gestiona el **pax base weight**, insumo directo de `skyops-md-weightbalance-module`. Corrige la idea de "tripulación asignada a vuelos".
- **Puente con PDC**: endpoints `/v1/pdc/crewmember` y `/v1/pdc/crewpos` consumen el maestro sincronizado por `pdc-extractor-job`.
- **Config inyectada por el shell**. Familia `skyops-md-*`.
