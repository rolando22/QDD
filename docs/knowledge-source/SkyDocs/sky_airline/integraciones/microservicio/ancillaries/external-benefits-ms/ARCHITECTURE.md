# external-benefits-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **integración con beneficios externos** (ej: Banco de Chile / apitravel).
Consulta y reporta los beneficios del partner externo contra su API. Es la capa de
integración del par con `external-benefits-bl`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `external-benefits-bl` (HTTP `v1/externalbenefits/*`)
- **Llamo a**: apitravel (partner externo)

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/externalbenefits/consult-benefits/bch` | Consultar beneficios (partner) |
| `POST` | `/v1/externalbenefits/report-benefits/bch` | Reportar uso |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Integración directa con el **partner de beneficios** (apitravel/BCH). Capa MS de `external-benefits-bl`.
