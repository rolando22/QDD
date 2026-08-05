# sky-app-design-system
> Versión: (lib) | Última actualización: 07-07-2026

**Design system de la app móvil** (React Native). Librería de componentes UI y
tokens de diseño para `sky-app` (la app de SKY Airline). Provee los building blocks
visuales consistentes (botones, inputs, tipografía, colores) del canal móvil, en
paralelo a `designsystem`/`sky-design-system` (web).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consume**: [`sky-app`](../../app/sky-app/ARCHITECTURE.md) (app móvil React Native)
- **No llama a servicios**: es UI pura

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | React Native |
| Empaquetado | Librería de componentes |
| Uso | Design system del canal móvil |

---

## Propósito

Componentes y tokens de diseño (colores, tipografía, espaciados, botones, inputs)
para mantener consistencia visual en la app móvil.

---

## Flujo principal

```
1. sky-app importa sky-app-design-system
2. Usa los componentes/tokens del design system móvil
3. UI consistente con la marca en iOS/Android
```

---

## Setup local

```bash
npm install
```

---

## Notas especiales

- Equivalente **móvil** de `designsystem`/`sky-design-system` (web). El canal móvil (React Native) tiene su propio design system por las diferencias de plataforma.
- Consumido por `sky-app` (ver su `ARCHITECTURE.md`).
