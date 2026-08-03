# support
> Versión: (root-config) | Última actualización: 07-07-2026

**Shell / root-config del portal de soporte/atención** (`@skyairline/root-config`).
Contenedor single-spa que monta la experiencia de soporte interno ("CDAIN"):
navbar, settings y el home de soporte. Es un shell pequeño y acotado al área de
atención/soporte.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Es el contenedor raíz** del portal de soporte
- **Orquesta**: `@org/navbar`, `@org/settings`, `@skyairline/cdain-home` (= `support-home`)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Orquestador | single-spa + single-spa-layout |
| Carga de MFEs | SystemJS + import-map |
| Build | webpack (`webpack-config-single-spa`) |
| Package name | `@skyairline/root-config` |

---

## MFEs orquestados

| MFE | Rol |
|-----|-----|
| `@org/navbar` | Barra de navegación |
| `@org/settings` | Configuración |
| `@skyairline/cdain-home` | Home de soporte (repo `support-home`) |

---

## Flujo principal

```
1. El navegador carga el shell support (single-spa)
2. System.import de navbar + settings + cdain-home
3. Monta el layout del portal de soporte
```

---

## Setup local

```bash
npm install
npm start
```

---

## Notas especiales

- Shell **acotado a soporte/atención** ("CDAIN"); mucho más pequeño que `retail`/`mmb`.
- El home (`@skyairline/cdain-home`) vive en el repo `support-home`.
