# business-cms-app
> Versión: (payload-cms) | Última actualización: 07-07-2026

**CMS de administración del canal corporativo (B2B)**, construido con **Payload CMS** sobre
Next.js + MongoDB (mismo stack que `is-cms-app`/`flight-cms-app`). Administra la creación de
empresas y su auditoría desde un panel, con auth por Users/Accounts (Entra ID). Es un stack
atípico (Payload/Next, no NestJS).

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Stack
| Componente | Tecnología |
|------------|-----------|
| Framework | Next.js + Payload CMS |
| Base de datos | MongoDB |
| Auth | Payload Users/Accounts (Entra ID) |

---

## Colecciones Payload
`Users`, `Accounts`, `Create-business`, `Auditoria`.

---

## Notas especiales
- **Payload CMS** del canal B2B (alta de empresas + auditoría). Tercer Payload CMS del ecosistema (con `is-cms-app` y `flight-cms-app`). Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
