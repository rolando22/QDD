# app-landing-wallet
> Versión: 1.0.0 | Última actualización: 14-07-2026

Microfrontend **landing (informativo/marketing) de la billetera Sky (Travel Bank)**. Es una página de aterrizaje puramente presentacional que explica los beneficios de la wallet, muestra FAQ, alianzas y accesos de ayuda/CTA. No consume backend: es contenido estático que el shell monta como `single-spa`.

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
| MFE | **single-spa** (`@skyairline/app-landing-wallet`) |
| Contenido | estático (sin backend) |
| Build | vue-cli-service (`qa`/…) |

---

## Estructura principal

```
src/
├── App.vue
├── main.ts              # single-spa lifecycles
└── components/
    ├── Hero.vue, Banner.vue, BannerSecondary.vue
    ├── FQA.vue          # FAQ
    ├── Alliances.vue    # alianzas
    └── HelpContact.vue  # ayuda/contacto
```

---

## Flujo principal

```
1. El shell monta el MFE en la ruta de la landing de wallet
2. Renderiza secciones estáticas (Hero, beneficios, FAQ, alianzas, contacto)
3. CTAs enlazan a la activación/uso de la wallet (en otros MFEs)
```

---

## Notas especiales

- **Presentacional puro**: no llama a servicios; es contenido de marketing. Uno de la familia `app-landing-*`.
- Cambios de copy/imagenes se hacen en los componentes; no hay lógica de negocio.
