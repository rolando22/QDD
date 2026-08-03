# payment-link
> Versión: (root-config) | Última actualización: 07-07-2026

**Shell / root-config del flujo de Payment Link**. Contenedor single-spa que monta la
experiencia de pago por link: header/footer, login (retail y business), el MFE de
payment link, el proceso de pago, la confirmación, el carrito y el éxito (kiosk). Es el
shell que orquesta el pago de un link enviado al cliente.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Es el contenedor raíz** del flujo Payment Link (single-spa)
- **Orquesta**: `app-retail-payment-link`, `app-retail-payment-process`, `app-retail-confirmation-payment-link`, `app-shopping-cart`, login (retail/business), `kiosk-success`

---

## Stack
| Componente | Tecnología |
|------------|-----------|
| Orquestador | single-spa + single-spa-layout |
| Package name | `@skyairline/root-config` (payment-link) |

---

## MFEs orquestados
| Rol | MFE |
|-----|-----|
| Layout | `app-retail-header`, `app-retail-footer`, `app-retail-sidebar`, `app-business-header` |
| Login | `app-sky-login`, `app-business-login` |
| Payment link | `app-retail-payment-link`, `app-retail-confirmation-payment-link` |
| Pago | `app-retail-payment-process`, `app-shopping-cart`, `app-retail-wallet` |
| Éxito | `kiosk-success` |

---

## Flujo principal
```mermaid
sequenceDiagram
    participant U as Cliente (link)
    participant SH as payment-link (shell)
    participant PL as app-retail-payment-link
    participant PP as app-retail-payment-process
    U->>SH: abre el payment link
    SH->>PL: monta el MFE de payment link
    PL->>PP: proceso de pago
    SH->>SH: app-retail-confirmation-payment-link (resultado)
```

---

## Setup local
```bash
npm install && npm start
```

---

## Notas especiales
- Shell del **flujo Payment Link**; su backend de procesamiento es `process-payment-link-bl`. Ver [flujo-pago-wallet.md](../../../../flujos/flujo-pago-wallet.md).
