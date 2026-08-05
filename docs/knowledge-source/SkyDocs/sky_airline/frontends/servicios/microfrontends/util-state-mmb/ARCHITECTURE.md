# util-state-mmb
> Versión: 1.3.0 | Última actualización: 07-07-2026

**Store compartido de Manage My Booking (MMB)**. Módulo utility single-spa que
expone stores Pinia con el estado transversal de MMB: la orden/reserva en curso
(`OrderStore`) y la configuración/preferencias (`SettingsStore`). Permite que los
MFEs de MMB (dashboard, cambio, servicios, devolución) compartan el mismo contexto
de reserva en runtime.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: los MFEs de MMB (`mmb-dashboard`, `mmb-exchange`, `mmb-refund`, `mmb-ffn`, etc.) vía import-map
- **No llama a servicios**: es estado compartido (Pinia); usa axios sólo si algún store lo requiere

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Empaquetado | single-spa utility (`ts-config-single-spa`, `webpack-config-single-spa-ts`) |
| Estado | Pinia |
| Package name | `@skyairline/util-state-mmb` |

---

## Estructura principal

```
src/
├── skyairline-util-state-mmb.ts    # entrypoint del módulo
└── state/
    ├── OrderStore.ts               # estado de la orden/reserva en curso
    └── SettingsStore.ts            # useSettingsStore('settingsStore') — config/preferencias
```

---

## Stores (Pinia)

| Store | Contenido |
|-------|-----------|
| `OrderStore` | Orden/reserva activa de MMB (PNR, itinerario, contexto de gestión) |
| `settingsStore` (`useSettingsStore`) | Configuración/preferencias de la sesión MMB |

---

## Flujo principal

```
1. Un MFE de MMB hace System.import("@skyairline/util-state-mmb")
2. OrderStore → lee/escribe la reserva en curso
3. SettingsStore → configuración de la sesión
4. El contexto de reserva se comparte entre todos los MFEs de MMB
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Es el **estado central de MMB** (equivalente a `util-shopping-cart` para el flujo de venta): los MFEs de gestión de reserva lo comparten.
