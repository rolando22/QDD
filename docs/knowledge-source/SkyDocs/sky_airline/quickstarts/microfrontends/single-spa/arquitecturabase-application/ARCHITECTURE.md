# arquitecturabase-application
> Versión: 0.1.0 (plantilla "app-base", Vue 3) | Última actualización: 14-07-2026

**Plantilla / quickstart de referencia** para **microfrontends Vue single-spa** en Sky. No es una app productiva: es el scaffold del que parten los MFEs `app-*`/`mmb-*` (Vue + `single-spa-vue`). Trae la estructura estándar de un MFE (components/router/store/views), los lifecycles single-spa y el modo `standalone` para desarrollo aislado. Para arrancar, se reemplaza `app-base` por el nombre de la nueva app.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Rol**: plantilla base (quickstart). Se **copia** como punto de partida de nuevos MFEs single-spa.
- **No tiene** lógica de negocio propia; provee el esqueleto Vue + single-spa.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | **Vue 3** |
| MFE | **single-spa-vue** 2 (`@skyairline/app-base`) |
| Estructura | components / router / store / views |
| Build | vue-cli-service (`qa`, `standalone`) |

---

## Estructura de referencia

```
src/
├── main (single-spa lifecycles: bootstrap/mount/unmount)
├── components/
├── views/
├── router/
├── store/
└── assets/
public/
```

---

## Cómo usar

```
1. Reemplazar "app-base" por el nombre de la nueva app (package.json, package-lock.json, etc.)
2. npm install
3. npm run serve            # modo qa
4. npm run serve:standalone # desarrollo aislado
```

---

## Notas especiales

- **Referencia arquitectónica, no runtime**: base de los MFEs Vue single-spa del ecosistema (`app-landing-*`, `app-business-*`, `mmb-*`, etc.).
- **Vue 3 + single-spa-vue**: no confundir con `arquitecturabase-portal-shell-vuejs` (el **shell** que monta MFEs) ni con `arquitecturabase-vue3` (SPA Vite standalone).
