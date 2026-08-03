# document-manager
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **gestión de documentos** de la orden (comprobantes, facturas, boarding
docs). Crea el documento a partir de plantilla + datos y lo traza. Es la capa central de
generación de documentos del dominio orden; `document-manager-retrieve` lo consume para
recuperar/enviar.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `document-manager-publisher`, `document-manager-retrieve` (HTTP `v1/create-document`)
- **Llamo a**: `document-manager-retrieve`, `business-document`

---

## Stack
- Node.js + NestJS · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `create-document` | Genera el documento (plantilla + datos) |
| `trace` | Traza la operación |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/create-document` | Crear documento |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Núcleo de **generación de documentos** de orden; par con `document-manager-retrieve` (recupera/envía) y `-publisher`/`-subscriber` (mensajería).
