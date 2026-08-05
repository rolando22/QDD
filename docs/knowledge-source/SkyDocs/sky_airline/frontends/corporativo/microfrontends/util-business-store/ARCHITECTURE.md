# util-business-store
> Versión: 0.9.0 | Última actualización: 07-07-2026

**Store compartido del portal corporativo** (Business/B2B). Módulo utility
single-spa que expone un store Pinia global (`useGlobalStore`) con el estado
transversal del canal corporativo (empresa, usuario, sesión, contexto de compra),
persistido, para que los MFEs del portal B2B compartan un mismo estado en runtime.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: los MFEs del portal corporativo (`app-business-travels`, `app-business-*`, `util-business-common`) vía import-map
- **No llama a servicios**: es solo estado compartido (Pinia)
- **Persistencia**: `pinia-plugin-persist`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Empaquetado | single-spa utility (`ts-config-single-spa`, `webpack-config-single-spa-ts`) |
| Estado | Pinia (+ `pinia-plugin-persist`) |
| Package name | `@skyairline/util-business-store` |

---

## Estructura principal

```
src/
├── skyairline-util-business-store.ts   # entrypoint del módulo
├── pinia.ts                            # instancia de Pinia
├── store/index.ts                      # useGlobalStore(STORE_KEY) → BusinessState
├── types/store.ts                      # BusinessState
├── utils/index.ts
```

---

## Store: `useGlobalStore(STORE_KEY)`

| Aspecto | Detalle |
|---------|---------|
| Estado | `BusinessState` (contexto del canal corporativo: empresa, usuario, sesión, compra) |
| Inicialización | `{ ...cloneDeep(defaultState) }` |
| Actions | mutaciones del estado corporativo |
| Persistencia | `pinia-plugin-persist` (sobrevive recargas) |

---

## Flujo principal

```
1. Un MFE corporativo hace System.import("@skyairline/util-business-store")
2. useGlobalStore(STORE_KEY) → lee/escribe el estado del canal B2B
3. El estado (persistido) se comparte entre todos los MFEs del portal corporativo
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Es el equivalente corporativo de los otros stores single-spa (`util-auth-store`, `util-payment-management-store`): estado compartido entre MFEs, no lógica de negocio.
- Versión temprana (`0.9.0`).
- Relacionado con `util-business-common` / `util-business-events` (utilidades del canal B2B).
