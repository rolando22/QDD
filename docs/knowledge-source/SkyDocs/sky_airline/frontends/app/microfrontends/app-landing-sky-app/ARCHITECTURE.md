# app-landing-sky-app
> Versión: 1.0.2 | Última actualización: 14-07-2026

Microfrontend **landing (marketing) de la app móvil Sky**. Página de aterrizaje puramente presentacional que promueve la descarga y beneficios de `sky-app` (hero, banners, alianzas). No consume backend: es contenido estático que el shell monta como `single-spa`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del sitio (single-spa).
- **HTTP**: ninguno — MFE presentacional (sin `api/`, sin axios).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript |
| MFE | **single-spa** (`@skyairline/app-landing-sky-app`) |
| Contenido | estático (sin backend) |
| Build | vue-cli-service |

---

## Estructura principal

```
src/
├── App.vue
├── main.ts              # single-spa lifecycles
└── components/          # Hero, Banner, BannerSecondary, Alliances
```

---

## Notas especiales

- **Presentacional puro**: sin llamadas a servicios; contenido de marketing para la descarga de la app. Familia `app-landing-*`.
- Los CTAs enlazan a las tiendas (App Store / Play Store) — cambios de copy/imágenes en los componentes.
