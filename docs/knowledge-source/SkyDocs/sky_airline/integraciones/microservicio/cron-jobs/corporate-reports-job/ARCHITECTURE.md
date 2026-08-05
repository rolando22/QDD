# corporate-reports-job
> Versión: (bl/ms) | Última actualización: 07-07-2026

**Job de reportes corporativos.** Cron que dispara la generación del reporte semanal de las empresas (`trigger-weekly-report`) en `corporate-reports-bl`. Automatiza la reportería B2B periódica.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Corre como job** (cron) · **Llamo a**: `corporate-reports-bl`

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `trigger-weekly-report` | Dispara el reporte semanal |

---

## HTTP API
_Job (sin HTTP de negocio)._

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Dispara el reporte semanal de `corporate-reports-bl`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
