# app-landing-voucher
> Versión: 1.0.x | Última actualización: 14-07-2026

Microfrontend **landing (informativo) de vouchers/compensaciones** de Sky. Página presentacional que explica qué son y cómo usar los vouchers, mediante bloques de contenido (`ContentSection`). No consume backend: es contenido estático montado por el shell como `single-spa` (la consulta/canje real de vouchers vive en otros MFEs/BL del dominio wallet).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del sitio (single-spa), dominio MDP.
- **HTTP**: ninguno — MFE presentacional (`App.vue` + `ContentSection.vue`).

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript |
| MFE | **single-spa** (`@skyairline/app-landing-voucher`) |
| Contenido | estático (sin backend) |

---

## Notas especiales

- **Presentacional**: informa sobre vouchers; el canje/consulta lo hacen wallet/giftcards-vouchers. Precisa el "consulta y canje" del doc previo.
- Familia `app-landing-*` (bloques `Content*`).
