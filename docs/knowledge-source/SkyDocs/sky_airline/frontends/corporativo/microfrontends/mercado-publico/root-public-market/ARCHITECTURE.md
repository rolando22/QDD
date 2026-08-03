# root-public-market
> Versión: (root-config) | Última actualización: 07-07-2026

**Shell / root-config del portal de Mercado Público** (compras estatales). Contenedor
single-spa que monta la experiencia del canal de licitaciones públicas: header,
home, gestión de negocio, viajes, declaración jurada, pago y confirmación. Ver
[flujo-corporativo.md](../../../../../flujos/flujo-corporativo.md).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Es el contenedor raíz del portal Mercado Público** (single-spa)
- **Orquesta**: MFEs `app-public-market-*` + business + pago

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Orquestador | single-spa + single-spa-layout |
| Package name | `root-public-market` (`@skyairline/root-config`) |

---

## MFEs orquestados

| Rol | MFE |
|-----|-----|
| Layout | `app-public-market-header`, `app-business-navbar`, `app-retail-footer` |
| Home / gestión | `app-public-market-home`, `app-business-management` |
| Viajes | `app-business-travels` |
| Declaración jurada | `app-public-market-declaration` |
| Pago | `app-retail-payment-process`, `purchase-confirmation-mfe` |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant U as Comprador estatal
    participant SH as root-public-market (shell)
    participant M as MFEs mercado público

    U->>SH: entra al portal Mercado Público
    SH->>M: home / management / travels
    M->>M: app-public-market-declaration (declaración jurada)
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

- Shell del canal **Mercado Público** (post-compra/gestión). El de la **compra inicial** estatal es `root-public-market-initial-sale`.
- Incluye la **declaración jurada** (`app-public-market-declaration`), requisito legal del canal.
