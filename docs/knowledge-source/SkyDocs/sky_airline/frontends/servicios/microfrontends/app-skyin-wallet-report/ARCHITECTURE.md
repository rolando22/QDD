# app-skyin-wallet-report
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microfrontend de **reportes del wallet** (backoffice interno). Es la interfaz con
la que los equipos consultan y visualizan los reportes de la operación del wallet,
en particular los movimientos y cuentas Travel Bank. Es el frontend de consulta
sobre el dominio wallet/travel-bank.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell/root-config de backoffice (single-spa)
- **Llamo a** (vía `services/`): `travel-bank-account-management-ms` (movimientos/cuentas Travel Bank)
- **Relacionado**: `wallet-reports-bl` (generación de reportes a S3)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 + TypeScript |
| MFE | single-spa-vue |
| Estado | Pinia |
| UI | ant-design-vue + `eslint-plugin-vuejs-accessibility` |
| Ruteo | vue-router |
| HTTP | Axios |
| Package name | `@skyin/app-skyin-wallet-report` |

---

## Estructura principal

```
src/
├── views/
│   └── WalletReportLayout.vue        # layout del reporte
├── services/
│   ├── travel-bank-account-management-ms.ts
│   └── travel-bank-account.service.ts
├── components/ · store/ · router/
```

---

## Servicios consumidos

| Servicio | Uso |
|----------|-----|
| `travel-bank-account-management-ms` | Movimientos y cuentas Travel Bank para el reporte |

---

## Flujo principal

```
1. El shell de backoffice monta el MFE (single-spa)
2. WalletReportLayout → filtros del reporte
3. services/travel-bank-account-management-ms → obtiene movimientos/cuentas
4. Renderiza el reporte (tablas)
```

---

## Setup local

```bash
npm install
npm run serve
```

---

## Notas especiales

- El prefijo `skyin` indica que es un MFE **interno** (backoffice) del dominio wallet.
- Consulta directamente `travel-bank-account-management-ms`; los reportes masivos/exportables los genera `wallet-reports-bl` (a S3).
