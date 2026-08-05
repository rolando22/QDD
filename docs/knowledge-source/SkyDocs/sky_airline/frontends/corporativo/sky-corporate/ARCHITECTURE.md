# sky-corporate
> Versión: 3.8.1 | Última actualización: 07-07-2026

**Portal corporativo (SPA) de Sky** — la aplicación web completa del canal B2B/
empresas. Es una SPA Vue 2 grande y madura (478 componentes) con su propio store,
router, capa de servicios/API y control de acceso por permisos (CASL). Cubre la
experiencia corporativa: home, reservas, viajes, wallet corporativo, perfil y
administración. Ver [flujo-corporativo.md](../../../flujos/flujo-corporativo.md).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Es la app del canal corporativo**: consume los MS B2B (`business-*`, `public-market-*`) y de wallet
- **Auth/permisos**: CASL (`@casl/vue`) para autorización por rol
- **Convive con**: los MFEs corporativos (`app-business-*`, `util-business-*`) — este es el portal "clásico" (monolito SPA)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 (Options + `vue-function-api`) |
| Estado | Vuex (`store_modules`) |
| Ruteo | vue-router |
| Autorización | CASL (`@casl/vue`) |
| UI | ant-design-vue |
| PWA | `@vue/cli-plugin-pwa` |
| Hosting | Express (sirve la SPA) |
| i18n | vue-i18n |
| Package name | `sky-corporate` |

---

## Estructura principal

```
src/
├── views/ · components/ · modules/       # UI (478 componentes)
├── store_modules/                        # Vuex (layout, seatsLayout, ...)
├── api/ · services/                      # clientes HTTP a los MS corporativos
├── router/ · mixins/ · helpers/ · resources/ · models/ · definitions/
├── constants/ · config/ · lang/ · assets/
```

---

## Áreas funcionales

| Área | Detalle |
|------|---------|
| Home / apps | `Home`, `MainCorporate`, `AppsSection` (accesos a módulos) |
| Reservas / viajes | Gestión de reservas B2B |
| Wallet corporativo | Saldo/movimientos de la empresa |
| Administración | Usuarios, permisos (CASL) |

---

## Flujo principal

```
1. El usuario corporativo entra al portal (sky-corporate SPA)
2. CASL resuelve permisos por rol
3. Navega entre módulos (home, reservas, wallet, admin)
4. api/services → llama a los MS B2B (business-users, business-bookings, ...)
```

---

## Setup local

```bash
npm install
npm run serve
```

---

## Notas especiales

- **SPA monolítica** grande (478 componentes, Vue 2) — el portal corporativo "clásico". Los MFEs `app-business-*` representan la modernización hacia single-spa.
- Se sirve con Express (dependencia `express` para el hosting).
- Candidato a modernización/migración a Vue 3 + single-spa.
