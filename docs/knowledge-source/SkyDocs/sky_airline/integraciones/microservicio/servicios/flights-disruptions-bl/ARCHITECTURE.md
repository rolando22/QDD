# flights-disruptions-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **disrupciones de vuelo**. Detecta y expone las disrupciones
(cancelaciones/demoras que rompen conexiones), verifica los vuelos conectados afectados y
extrae el manifiesto de pasajeros afectados. Alimenta la operación de reacomodación y las
notificaciones de contingencia.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: operaciones/atención (HTTP)
- **Llamo a**: `flights`, `booking`, `notification`

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `get-disruptions` | Lista las disrupciones |
| `verify-connected-flights` | Verifica conexiones afectadas |
| `extract-manifest` | Manifiesto de pasajeros afectados |

---

## Flujo principal
```
1. Operaciones → consulta disrupciones
2. verify-connected-flights → conexiones rotas
3. extract-manifest → afectados (→ reacomodación/contingencia)
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Detecta **disrupciones** y afectados; alimenta [flujo-afectaciones.md](../../../../flujos/flujo-afectaciones.md). Conserva scaffold (`jsonplaceholder.client`).
