# 🚨 REPO DE INFRAESTRUCTURA / CONFIGURACIÓN — SIN CÓDIGO DE APLICACIÓN

> Este repo es **infra / configuración** (YAML/Helm, CI templates, secretos, registries o plantillas), no un servicio con lógica de negocio. Un resumen breve es lo apropiado: **no amerita mapeo profundo**.

---

# util-feature-flags
> Versión: (varios) | Última actualización: 12-07-2026

**Utilidad de feature flags para los microfrontends** (`@skyairline/util-feature-flags`). Librería SystemJS que envuelve el cliente **Flagsmith** para que los MFEs single-spa consulten flags de forma centralizada. Habilita/deshabilita features en el front del ecosistema.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Stack / Notas
- **JS/SystemJS** (webpack single-spa, dep clave: `flagsmith`). Único archivo `src/skyairline-util-feature-flags.js`. Módulo compartido en el import-map de los shells. Complementa al endpoint `featureflag` del backend (`is-cms-app`).
