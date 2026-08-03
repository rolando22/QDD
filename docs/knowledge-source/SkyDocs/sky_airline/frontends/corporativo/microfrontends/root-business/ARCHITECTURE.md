# root-business
> Versión: (root-config) | Última actualización: 07-07-2026

**Shell / root-config del portal corporativo (B2B)**. Contenedor single-spa que
monta la experiencia de empresa: header/navbar, login corporativo, home, gestión,
pasajeros, viajes, pago y confirmación. Es el shell moderno (single-spa) del canal
B2B — la evolución del monolito `sky-corporate`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Es el contenedor raíz del portal B2B** (single-spa)
- **Orquesta**: MFEs `app-business-*` + pago + confirmación

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Orquestador | single-spa + single-spa-layout |
| Package name | `root-business` (`@skyairline/root-config`) |

---

## MFEs orquestados

| Rol | MFE |
|-----|-----|
| Layout | `app-business-header`, `app-business-navbar`, `app-retail-footer` |
| Auth | `app-business-login` |
| Home / gestión | `app-business-home`, `app-business-management` |
| Reservas / pasajeros | `app-business-travels`, `app-business-passengers` |
| Pago | `app-retail-payment-process`, `purchase-confirmation-mfe` |
| Error | `app-page-error` |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant U as Usuario corporativo
    participant SH as root-business (shell)
    participant LOG as app-business-login
    participant M as MFEs B2B

    U->>SH: entra al portal corporativo
    SH->>LOG: login (business-login)
    SH->>M: home / travels / passengers / management
    Note over M: pago via app-retail-payment-process
```

---

## Setup local

```bash
npm install
npm start
```

---

## Notas especiales

- Shell **moderno (single-spa)** del canal B2B; convive con `sky-corporate` (monolito SPA) — la migración va de aquel a este.
- Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).
