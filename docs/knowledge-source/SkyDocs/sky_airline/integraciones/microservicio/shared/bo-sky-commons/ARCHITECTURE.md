# bo-sky-commons
> Versión: (Express, `SkyCommons`) | Última actualización: 14-07-2026

Servicio/base **común de backoffice** de Sky. Concentra utilidades transversales que usan los gateways/portales `bo-sky-*`: **generación de PDF**, **envío de correos** (con plantillas por país — `mail_content_pe/cl/br.html`), manejo de **facturas/invoices**, protección corporativa (middleware `corpProtection`) y validadores comunes. Evita reimplementar estas capacidades en cada backoffice.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por**: los gateways/backoffices `bo-sky-*` (corporate-gateway, financialgateway, dpgateway) que necesitan PDF/mail/invoices comunes.
- **Base de datos**: MongoDB (Mongoose 5).
- **Auth/protección**: middleware `corpProtection`.

---

---

## Stack

- Runtime: **Node.js + Express 4** (`index.js`)
- Base de datos: **MongoDB** (Mongoose 5)
- Capacidades: PDF, mail (SMTP/templating), invoices
- Docs: Swagger (`/api-docs.json`)

---

## Módulos principales (`modules/`)

| Módulo | Función |
|--------|---------|
| `pdf.js` | Generación de documentos PDF |
| `mail.js` | Envío de correos (plantillas `mail_content_{pe,cl,br}.html`) |
| `invoices.js` | Manejo de facturas |

Middleware: `corpProtection.js`; validadores en `validators/`.

---

## HTTP API

Expone principalmente health/probes (`/health`, `/ready`, `/live`, `/`, `/api-docs.json`); las capacidades PDF/mail/invoices se consumen desde los módulos por los backoffices.

---

## Notas especiales

- **Base compartida del backoffice**: cambios aquí (formato PDF, plantillas de mail por país) impactan a varios `bo-sky-*`.
- **Plantillas de correo por país** (PE/CL/BR): la localización del contenido vive en los `.html`.
- Stack Express + Mongoose 5 (antiguo), coherente con la familia `bo-sky-*`.
