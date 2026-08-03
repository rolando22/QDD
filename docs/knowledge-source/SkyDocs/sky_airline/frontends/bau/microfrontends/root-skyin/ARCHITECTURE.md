# root-skyin
> Versión: (root-config) | Última actualización: 07-07-2026

**Shell / root-config del portal interno SKYIN** (backoffice de operaciones). Es el
contenedor single-spa que monta todos los módulos internos de SKYIN: home, header,
notificaciones, órdenes, refunds/payout, afectaciones, manifiestos, ADP, business
management, financiero, IGV, ventas indirectas, bundles, routers, etc. Es la puerta
de entrada de toda la suite de backoffice. Ver [flujo-backoffice-skyin.md](../../../../flujos/flujo-backoffice-skyin.md).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Es el contenedor raíz de SKYIN**: monta ~20+ MFEs/módulos internos vía single-spa
- **Auth**: `@sky/app-auth-cloud` + `skyin-auth-module`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Orquestador | single-spa + single-spa-layout |
| Carga de MFEs | SystemJS + import-map |
| Package name | `root-skyin` (`@skyairline/root-config`) |

---

## MFEs / módulos orquestados (selección)

| Grupo | Módulos |
|-------|---------|
| Layout / auth | `app-skyin-header`, `app-skyin-home`, `app-skyin-notifications`, `app-auth-cloud` |
| Devoluciones | `app-skyin-payout-refund`, `app-skyin-payout-payroll`, `app-skyin-refunds` |
| Operaciones | `app-skyin-affectations`, `app-skyin-adp-manifest`, `app-skyin-manifest`, `app-skyin-routers` |
| Comercial / ventas | `app-indirect-sale`, `app-dynamic-bundles-deployment-module`, `aeropathways-manager-module` |
| Finanzas | `app-financial-module`, `app-igv-statement`, `app-fit-information` |
| Corporativo / orden | `app-skyin-business-management`, `app-skyin-order`, `app-skyin-check-out` |

> Lista completa: `src/*layout*.html`.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant U as Operador interno
    participant SH as root-skyin (shell)
    participant AUTH as skyin-auth / app-auth-cloud
    participant M as Módulos SKYIN

    U->>SH: entra al portal interno
    SH->>AUTH: autentica (auth cloud)
    SH->>M: monta header + home + módulo de la ruta
    Note over M: payout/refunds, afectaciones, finanzas, manifiestos, orden...
```

---

## Setup local

```bash
npm install
npm start
```

---

## Notas especiales

- Es el **shell de todo el backoffice interno** (SKYIN); el mapa de módulos que orquesta es el índice real de la suite (complementa [flujo-backoffice-skyin.md](../../../../flujos/flujo-backoffice-skyin.md)).
- Dominio `bau` (Business As Usual / operaciones internas).
