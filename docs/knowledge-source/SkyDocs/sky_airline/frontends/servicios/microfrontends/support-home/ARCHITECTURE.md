# support-home
> Versión: 2.0.0 | Última actualización: 07-07-2026

Microfrontend **home del portal de soporte** ("CDAIN"). Es la pantalla de inicio
del área de atención/soporte que monta el shell `support`. Actualmente es un MFE
mínimo (prácticamente solo el `App.vue` raíz) — punto de entrada del portal de
soporte, a expandir con las herramientas de atención.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell `support` (como `@skyairline/cdain-home`)
- **Convive con**: `@org/navbar`, `@org/settings`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| MFE | single-spa-vue |
| Build | `@vue/cli-service` |
| Package name | `@skyairline/cdain-home` |

---

## Estructura principal

```
src/
└── App.vue        # raíz del MFE (home de soporte)
```

---

## Flujo principal

```
1. El shell support monta @skyairline/cdain-home (single-spa)
2. Renderiza App.vue (home de soporte)
```

---

## Setup local

```bash
npm install
npm run serve
```

---

## Notas especiales

- MFE **mínimo** (un solo componente): es el placeholder/base del home de soporte.
- El nombre del paquete (`cdain-home`) difiere del nombre del repo (`support-home`).
