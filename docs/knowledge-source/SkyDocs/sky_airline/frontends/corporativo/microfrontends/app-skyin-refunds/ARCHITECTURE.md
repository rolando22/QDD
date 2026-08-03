# app-skyin-refunds
> Versión: 1.2.1 | Última actualización: 14-07-2026

Microfrontend del backoffice interno **SkyIn** para la **consulta y reportería de reembolsos (refunds)**. Permite filtrar y ver reportes de las devoluciones/reembolsos procesados, apoyándose en las BL de payout-refund y refund-myrainfo. Es un módulo `single-spa` del dominio de devoluciones.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del backoffice **SkyIn** (single-spa, puerto dev 8083).
- **Yo llamo (HTTP)** — vía APIM con subscription keys:
  - `payout-refund-bl` (`VUE_APP_PAYOUT_REFUND_BL_URL`) — reembolsos/payout
  - `refund-myrainfo-bl` (`VUE_APP_REFUND_MYRAINFO_BL_URL`, `..._REPORTS_PATH`) — datos/reportes de refund (Myra)
- **Rutas**: `/refund-filters` (filtros), vista `Reports`.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| MFE | **single-spa** (`@skyin/app-skyin-refunds`, import-map) |
| HTTP | Axios (un client por servicio en `src/api/`) vía APIM |
| Build | vue-cli-service (`local`/`qa`) |

---

## Endpoints / servicios consumidos

| Servicio | Config | Uso |
|----------|--------|-----|
| `payout-refund-bl` | `VUE_APP_PAYOUT_REFUND_BL_URL` | Reembolsos / payout |
| `refund-myrainfo-bl` | `VUE_APP_REFUND_MYRAINFO_BL_URL` (+ `_REPORTS_PATH`) | Datos y reportes de refund |

---

## Estructura principal

```
src/
├── api/
│   ├── payout-refunds/        # payout-refund-bl
│   └── refund-myrainfo-bl/    # refund-myrainfo-bl
├── views/Reports.vue          # reportería (con /refund-filters)
├── components/
```

---

## Flujo principal

```
1. Shell SkyIn monta el MFE
2. Usuario aplica filtros (/refund-filters)
3. Consulta reembolsos (payout-refund-bl) y reportes (refund-myrainfo-bl)
4. Renderiza Reports.vue
```

---

## Notas especiales

- **Consulta/reportería, no procesamiento**: la superficie es reportes + filtros de reembolsos (la ejecución del payout vive en `app-skyin-payout-payroll` / las BL). Precisa la idea de "procesamiento" del doc previo.
- **Scope `@skyin`** (backoffice interno). Se apoya en `refund-myrainfo-bl` y `payout-refund-bl`.
