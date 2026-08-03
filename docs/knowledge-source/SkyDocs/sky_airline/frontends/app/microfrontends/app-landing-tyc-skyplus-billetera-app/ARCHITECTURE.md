# app-landing-tyc-skyplus-billetera-app
> Versión: 1.0.x | Última actualización: 14-07-2026

Microfrontend **de términos y condiciones del programa SKY+ y de la billetera (Travel Bank)** embebido en la app móvil `sky-app`. Página puramente presentacional que renderiza el texto legal específico de SKY+/billetera. No consume backend: es contenido estático montado por el shell como `single-spa`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: la app móvil `sky-app` (single-spa), en las secciones de SKY+ / billetera.
- **HTTP**: ninguno — MFE presentacional (`App.vue` + texto legal).

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript |
| MFE | **single-spa** (`@skyairline/app-landing-tyc-skyplus-billetera-app`) |
| Contenido | estático (texto legal, sin backend) |

---

## Notas especiales

- **Contenido legal estático** específico de SKY+/billetera (loyalty + wallet). Par de `app-landing-terms-and-conditions-app` (T&C generales).
- Cambios se hacen editando el componente.
