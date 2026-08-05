# app-skyin-notifications
> Versión: 1.0.2 | Última actualización: 14-07-2026

Microfrontend del backoffice interno **SkyIn** para consultar el **tracking de notificaciones enviadas a clientes**. Muestra en una tabla el seguimiento de las notificaciones (estado/entrega) consultando el servicio de notificaciones. Es un módulo `single-spa` de consulta/auditoría.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del backoffice **SkyIn** (single-spa).
- **Yo llamo (HTTP)** — vía APIM (`VUE_APP_APIM_URL`, subscription key):
  - `GET /v1/notifications/trackings` (`services/customerNotification.ts`) — tracking de notificaciones a clientes.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript |
| MFE | **single-spa** (`@skyin/app-skyin-notifications`) |
| HTTP | Axios (`services/customerNotification.ts`) vía APIM |
| UI | tabla (`TableData.vue`), sweetalert |
| Router | vue-router |

---

## Estructura principal

```
src/
├── views/CustomerNotification.vue   # tabla de tracking
├── components/TableData.vue
├── services/customerNotification.ts # GET /v1/notifications/trackings
├── router/ · utils/sweetalert.ts
```

---

## Flujo principal

```
1. Shell SkyIn monta el MFE
2. CustomerNotification consulta /v1/notifications/trackings
3. Renderiza la tabla de seguimiento de notificaciones
```

---

## Notas especiales

- **Consulta/auditoría, no envío**: muestra el tracking de notificaciones; el envío lo hacen otros servicios (notification-bl, skyapp-cron-job). Precisa el doc previo.
- **Scope `@skyin`** (backoffice interno). MFE chico y acotado.
