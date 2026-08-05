# app-business-home
> Versión: 1.2.0 | Última actualización: 07-07-2026

Microfrontend **home del portal corporativo** (Business/B2B). Es la pantalla de
inicio del canal empresa: muestra los accesos principales (viajes, wallet,
reportes), el resumen de la cuenta corporativa y un QR (posiblemente para acceso/
identificación). Es el punto de entrada del portal B2B tras el login.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell/root-config del portal corporativo (single-spa)
- **Navega a**: los demás MFEs del canal (`app-business-travels`, wallet corporativo, etc.)
- **Estado compartido**: `util-business-store` (Pinia)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 + Vuex + Pinia |
| MFE | single-spa-vue |
| UI | ant-design-vue |
| QR | `qrcode.vue` |
| i18n | vue-i18n |
| HTTP | Axios |
| Package name | `@skyairline/app-business-home` |

---

## Estructura principal

```
src/
├── components/
│   ├── Home.vue          # home del portal corporativo
│   ├── HomeLink.vue      # accesos/links principales
│   ├── Wallet.vue        # resumen de wallet corporativo
│   └── HelloWorld.vue    # (scaffold, candidato a remover)
├── router/ · store/ · i18n/
```

---

## Flujo principal

```
1. El shell corporativo monta el MFE tras el login (single-spa)
2. Home.vue → muestra accesos (HomeLink) y resumen de Wallet
3. Lee estado del canal desde util-business-store
4. Usuario navega a viajes / wallet / reportes → otros MFEs
```

---

## Setup local

```bash
npm install
npm run serve
```

---

## Notas especiales

- Home del canal B2B; comparte estado con `util-business-store` y navega hacia `app-business-travels` y demás MFEs corporativos.
- Contiene `HelloWorld.vue` (scaffold) — candidato a eliminar.
