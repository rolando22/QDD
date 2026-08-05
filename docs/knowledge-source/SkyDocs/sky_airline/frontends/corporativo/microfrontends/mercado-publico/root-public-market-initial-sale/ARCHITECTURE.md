# root-public-market-initial-sale
> Versión: (root-config) | Última actualización: 07-07-2026

**Shell / root-config de la compra inicial de Mercado Público**. Contenedor
single-spa que monta el flujo de **venta inicial** (initial sale) para el canal de
compras estatales: buscador, selector de vuelos, pasajeros, servicios, asientos,
carrito, checkout y login. Reutiliza los MFEs de venta retail dentro del contexto
mercado público. Ver [flujo-compra.md](../../../../../flujos/flujo-compra.md) y [flujo-corporativo.md](../../../../../flujos/flujo-corporativo.md).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Es el contenedor raíz de la compra estatal** (single-spa)
- **Orquesta**: los MFEs de venta (retail) + los propios de mercado público

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Orquestador | single-spa + single-spa-layout |
| Package name | `root-public-market-initial-sale` (`@skyairline/root-config`) |

---

## MFEs orquestados

| Rol | MFE |
|-----|-----|
| Layout | `app-retail-header`, `app-retail-footer`, `app-retail-sidebar`, `app-public-market-header`, `util-chatbot-sdk` |
| Búsqueda / selección | `flight-box`, `is-flight-selector` |
| Pasajeros / servicios / asientos | `passenger-detail-mfe`, `ancillaries-mfe`, `seats-mfe` |
| Carrito / checkout | `app-shopping-cart`, `app-public-market-checkout` |
| Confirmación | `purchase-confirmation-mfe` |
| Cuenta / wallet | `app-sky-login`, `app-sky-registeraccount`, `app-retail-account-profile`, `app-retail-wallet` |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant U as Comprador estatal
    participant SH as root-public-market-initial-sale
    participant M as MFEs de venta (retail + PM)

    U->>SH: inicia compra estatal
    SH->>M: flight-box → is-flight-selector → passenger → ancillaries → seats
    M->>M: app-shopping-cart → app-public-market-checkout
    M->>M: purchase-confirmation-mfe
```

---

## Setup local

```bash
npm install
npm start
```

---

## Notas especiales

- Reutiliza casi todos los MFEs de **venta retail** dentro del contexto mercado público (mismo import-map, distinto shell). Complementa a `retail` (venta B2C) y `root-public-market` (gestión estatal).
