# app-landing-terms-and-conditions-app
> Versión: 1.0.x | Última actualización: 14-07-2026

Microfrontend **de términos y condiciones generales** embebido en la app móvil `sky-app`. Página puramente presentacional que renderiza el texto legal de T&C. No consume backend: es contenido estático montado por el shell como `single-spa`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: la app móvil `sky-app` (single-spa) para mostrar los T&C.
- **HTTP**: ninguno — MFE presentacional (`App.vue` + texto legal).

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript |
| MFE | **single-spa** (`@skyairline/app-landing-terms-and-conditions-app`) |
| Contenido | estático (texto legal, sin backend) |

---

## Notas especiales

- **Contenido legal estático**: cambios de T&C se hacen editando el componente. Uno de los MFEs legales embebidos en la app.
- Par de `app-landing-tyc-skyplus-billetera-app` (T&C específicos de SKY+/billetera).
