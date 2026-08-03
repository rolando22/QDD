# skyin-send-mails-module
> Versión: 1.4.1 | Última actualización: 07-07-2026

Módulo de **backoffice de envío de mails de contingencia** (SKYIN). Librería Vue 2
embebible con la que operaciones/atención envía comunicaciones masivas a pasajeros
(por ejemplo, ante disrupciones), y consulta el histórico de envíos. Es el frontend
del servicio de mails de contingencia.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN
- **Llamo a** (vía `api/`): `sky-contingency-mails-bl` (envío + histórico); usa GCS (`/v0/b/skyairline-s`) para adjuntos/plantillas

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 (+ `@vue/composition-api`) |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue + FontAwesome |
| Charts / export | `vue-apexcharts`, `vue-json-to-csv` |
| Fechas | `vue-luxon` |
| i18n | vue-i18n |
| Package name | `@skyairline/skyin-send-mails-module` |

---

## Estructura principal

```
src/lib-components/
├── entry.ts / entry.esm.ts
├── modules/send-mail/          # gateway-module, send-mail.module
├── views/components/send-mail-components/
│   ├── send-mail-historical.vue   # histórico de envíos
│   ├── ErrorModal.vue · MessageConfirmation.vue
├── api/
│   └── sky-contingency-mails-bl.requests.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Envío | Componer y enviar mails de contingencia (`send-mail.module`) |
| Histórico | Consultar envíos previos (`send-mail-historical`) + export CSV |
| Feedback | Confirmaciones y errores (`MessageConfirmation`, `ErrorModal`) |

---

## Flujo principal

```
1. El portal SKYIN embebe el módulo
2. send-mail.module → compone la comunicación (plantilla/adjuntos desde GCS)
3. api/sky-contingency-mails-bl → envía el mail masivo
4. send-mail-historical → consulta el histórico de envíos
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Backend: `sky-contingency-mails-bl` (envío de comunicaciones de contingencia).
- Herramienta interna (SKYIN); típicamente usada ante disrupciones operacionales.
