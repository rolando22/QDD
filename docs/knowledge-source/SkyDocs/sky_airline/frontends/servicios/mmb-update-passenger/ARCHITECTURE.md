# mmb-update-passenger
> Versión: (mfe) | Última actualización: 07-07-2026

Microfrontend de **actualización de datos del pasajero** en *Manage My Booking* (MMB).
Permite al pasajero corregir/actualizar sus datos (nombre, contacto, documento) sobre una
reserva existente, recuperando el PNR y guardando los cambios.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me monta**: shell `mmb` (single-spa)
- **Llamo a** (vía `services/`): find-pnr, reservation-bff, update-passenger, contactablity-bl

---

## Stack
| Componente | Tecnología |
|------------|-----------|
| Framework | Vue · single-spa-vue |
| HTTP | Axios |

---

## Estructura principal
```
src/
├── components/
│   ├── passenger-update-form.vue · header-information.vue
├── services/
│   ├── find-pnr.js · reservation-bff-client.js
│   ├── update-passenger.js · contactablity-bl-client.js
```

---

## Flujo principal
```
1. El shell MMB monta el MFE
2. find-pnr / reservation-bff → recupera la reserva y el pasajero
3. passenger-update-form → el usuario edita datos
4. update-passenger / contactablity-bl → guarda los cambios
```

---

## Setup local
```bash
npm install && npm run serve
```

---

## Notas especiales
- Gestión de **datos de pasajero** en MMB; usa `contactablity-bl` para datos de contacto. Ver [flujo-mmb.md](../../../flujos/flujo-mmb.md).
