# shipping-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **SKY Cargo (shipping)** — expone datos sobre envíos de carga.
Construido en **Express** (no NestJS). Responde consultas sobre el estado y la
información de los envíos de carga de Sky. Es una pieza del dominio cargo, separado
del negocio de pasajeros.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consultan**: sistemas/portales de carga (SKY Cargo)
- **Dominio**: `servicios` (cargo)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | **Express** (no NestJS) |
| Base de datos | MongoDB (según config) |

---

## Propósito

> "Microservice back-end oriented to answer data about shipping SKY cargo." (README)

Responde información de **envíos de carga** (shipping): estado, tracking y datos del
envío.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CG as Portal / sistema SKY Cargo
    participant SH as shipping-ms (Express)
    participant DB as DB

    CG->>SH: consulta datos de envío (shipping)
    SH->>DB: lee estado/tracking
    SH-->>CG: información del envío
```

---

## Setup local

```bash
npm install
npm start
```

---

## Notas especiales

- **Dominio cargo** (SKY Cargo), distinto del negocio de pasajeros — poco acoplado con el resto del ecosistema documentado.
- Express clásico. Repo pequeño/específico.
