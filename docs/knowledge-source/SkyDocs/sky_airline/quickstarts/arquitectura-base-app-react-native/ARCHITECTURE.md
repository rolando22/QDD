# arquitectura-base-app-react-native
> Versión: 0.0.1 (plantilla "baseapp") | Última actualización: 14-07-2026

**Plantilla / quickstart de referencia** para apps móviles **React Native** en Sky. No es una app productiva: es el scaffold del que se derivan las apps móviles del ecosistema (`sky-app`). Trae de fábrica la estructura por capas (presentation / infrastructure), navegación, theming, i18n y el patrón de consumo de servicios/estado.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Rol**: plantilla base (quickstart). Se **copia** como punto de partida de nuevas apps RN.
- **No tiene** lógica de negocio propia; incluye stubs de screens, navigators, servicios y store.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | **React Native** + React 18 |
| Navegación | `@react-navigation` (native + stack + bottom-tabs) |
| i18n | `react-i18next` (`src/translations`) |
| Theming | temas propios (`src/theme`) |
| Arquitectura | capas `presentation` / `infrastructure` (services + store) + `hooks` |

---

## Estructura de referencia

```
src/
├── presentation/
│   ├── screens/        # pantallas
│   ├── navigators/     # stacks / tabs (react-navigation)
│   └── components/     # componentes de UI
├── infrastructure/
│   ├── services/       # clientes a APIs
│   └── store/          # estado global
├── hooks/              # hooks reutilizables
├── theme/              # themes + assets + componentes de theme
└── translations/       # i18n (resources)
```

Esta es la convención que replican las apps RN derivadas: UI en `presentation`, integraciones/estado en `infrastructure`, lógica reutilizable en `hooks`.

---

## Cómo usar

```bash
npm install
npm run ios       # react-native run-ios
npm run android   # react-native run-android
npm start         # metro bundler
```

---

## Notas especiales

- **Referencia arquitectónica, no runtime**: los ARCHITECTURE.md de apps RN derivadas deberían apuntar a esta plantilla para la estructura `presentation/infrastructure`.
- Las apps derivadas se distribuyen con **CodePush/OTA** vía `react-native-ota-server-ms`.
- Convive con otras plantillas base (`arquitectura-base-nodejs`, `arquitecturabase-vue3`, `arquitectura-base-nestjs-*`).
