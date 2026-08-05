# sky-design-system
> Versión: (lib) | Última actualización: 07-07-2026

**Design system publicable** de Sky (`@skyairline/sky-design-system`). Librería de
componentes UI (botones, inputs, tablas, radio buttons, links) empaquetada para
consumo por los portales/módulos. Es una de las dos bases de UI del ecosistema
(junto a `designsystem`, el design system principal en Vue 3).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: portales/módulos que necesitan los componentes base (`sky-*`)
- **No llama a servicios**: es UI pura

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| Empaquetado | Librería publicable |
| Package name | `@skyairline/sky-design-system` |

---

## Componentes (selección de ~39)

| Categoría | Componentes |
|-----------|-------------|
| Acciones | `sky-button`, `sky-button-link` |
| Formularios | `sky-radio-button`, inputs |
| Datos | `sky-tables` |
| ... | ~39 componentes con prefijo `sky-` |

---

## Flujo principal

```
1. Un portal/módulo importa @skyairline/sky-design-system
2. Usa los componentes sky-* (button, tables, radio-button, ...)
3. Estilo consistente con la marca
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- **Coexiste con `designsystem`** (el design system principal, Vue 3, ~150 componentes). Verificar con el equipo cuál es el vigente por contexto (este `sky-design-system` parece más acotado/específico).
