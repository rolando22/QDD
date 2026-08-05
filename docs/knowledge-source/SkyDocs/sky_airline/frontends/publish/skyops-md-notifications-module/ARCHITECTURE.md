# skyops-md-notifications-module
> Versión: 1.0.10 | Última actualización: 14-07-2026

Microfrontend de **notificaciones en tiempo real** del backoffice operacional **SkyOps**. Muestra al personal de operaciones las notificaciones del despacho (alertas/eventos) usando **Firebase** como canal realtime, con una lista de notificaciones y un componente de toast/notificación. Es un módulo `single-spa` transversal del shell de SkyOps.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell/root-config de **SkyOps** (single-spa), en `/notifications`.
- **Canal realtime**: **Firebase** (`lib-components/firebase-manager`) — recibe las notificaciones en vivo.
- **Estado**: Vuex propio (`store`) con las notificaciones.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| MFE | **single-spa** (`@skyairline/skyops-md-notifications-module`, publicable) |
| Realtime | **Firebase** (`firebase-manager/config.ts`) |
| Estado | Vuex (`store`) |
| Ruta | `/notifications` |

---

## Estructura principal

```
src/lib-components/
├── firebase-manager/       # config + conexión Firebase (realtime)
├── views/notifications-list.vue
├── components/sky-notification.vue   # toast/notificación
├── store/                  # estado de notificaciones
├── routes.ts               # /notifications
└── notifications-module.vue
```

---

## Flujo principal

```
1. El shell de SkyOps monta el MFE en /notifications
2. firebase-manager se conecta a Firebase (config del entorno)
3. Llegan notificaciones en vivo → se guardan en el store
4. notifications-list.vue las renderiza; sky-notification.vue muestra toasts
```

---

## Notas especiales

- **Realtime vía Firebase**: no consume un REST propio (a diferencia de otros `skyops-md-*`); el canal es Firebase. Requiere config Firebase por entorno.
- **Config inyectada por el shell**. Familia `skyops-md-*` (patrón `lib-components`).
