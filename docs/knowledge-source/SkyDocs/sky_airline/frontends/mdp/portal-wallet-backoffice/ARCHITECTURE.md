# portal-wallet-backoffice
> Versión: 1.39.0 | Última actualización: 07-07-2026

**Portal de backoffice del Wallet** de Sky. Es la aplicación web interna (Vue 2)
con la que los equipos operan la billetera: gestión de cuentas Travel Bank,
movimientos, devoluciones, gift cards, reportes y tableros. Es un SPA grande y
maduro (166 componentes Vue) con dashboards, tablas, formularios y control de
acceso por roles.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usuarios**: operadores internos de wallet/MDP
- **Llamo a**: microservicios de wallet/travel-bank (`travel-bank-account-management-ms`, `payout-refund-bl`, `sky-ms-wallet*`, etc.) vía axios
- **Auth**: control de acceso por roles (`vue-acl`)

> Nota: existe también `portal_wallet_back_office` (con guiones bajos) ya documentado. Este repo es `portal-wallet-backoffice` (con guiones) — verificar con el equipo si es una migración/rename o un portal distinto.

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 (Options API) |
| Estado | Vuex |
| Ruteo | vue-router |
| Autorización | vue-acl |
| UI | bootstrap-vue + FontAwesome |
| Charts | vue-apexcharts, vue-chartjs, vue-echarts |
| Tablas | vue-good-table, vuejs-smart-table |
| Forms | vuelidate, vue-form-wizard, vue2-editor, vue-select, vue-the-mask |
| Alertas | vue-sweetalert2 / vue-swal |
| Realtime | vue-socket.io |
| i18n | vue-i18n |
| HTTP | Axios (+ axios-mock-adapter en tests) |
| Package name | `portal-wallet-backoffice` |

---

## Estructura principal

```
src/
├── main.js
├── views/app/          # vistas principales del portal
├── containers/         # contenedores de layout
├── components/         # ~166 componentes .vue (tablas, forms, charts, modales)
├── api/                # clientes HTTP a los MS de wallet
├── store/              # Vuex (estado global)
├── auth/               # vue-acl (roles/permisos)
├── injector/           # inyección de dependencias/config
├── plugins/ · utils/ · lang/ · assets/ · __mocks__/
```

---

## Áreas funcionales (típicas de backoffice wallet)

| Área | Qué opera |
|------|-----------|
| Cuentas Travel Bank | Alta/consulta/edición de cuentas y saldos |
| Movimientos | Recargas, descuentos, ajustes, cashout |
| Devoluciones | Gestión de refunds/withdrawals |
| Gift cards | Emisión/redención |
| Reportes / dashboards | Charts (apex/echarts/chartjs), tablas exportables |
| Administración | Roles y permisos (vue-acl) |

---

## Flujo principal

```
1. Operador inicia sesión → vue-acl resuelve roles/permisos
2. Navega a un módulo (cuentas, movimientos, devoluciones, reportes)
3. api/* llama a los MS de wallet (travel-bank, payout-refund, sky-ms-wallet)
4. Renderiza tablas/dashboards (vue-good-table, apexcharts)
5. Ejecuta operaciones (recarga, ajuste, devolución) → POST/PATCH a los MS
```

---

## Setup local

```bash
npm install
npm run serve
npm run test:unit
```

---

## Notas especiales

- SPA **Vue 2** grande y de larga vida (166 componentes); candidato a modernización/migración a Vue 3.
- Concentra la operación manual del wallet — cambios acá tienen impacto operativo directo.
