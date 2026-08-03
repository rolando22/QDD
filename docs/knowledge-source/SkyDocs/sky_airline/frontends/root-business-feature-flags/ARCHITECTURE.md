# 🚨 REPO DE INFRAESTRUCTURA / CONFIGURACIÓN — SIN CÓDIGO DE APLICACIÓN

> Este repo es **infra / configuración** (YAML/Helm, CI templates, secretos, registries o plantillas), no un servicio con lógica de negocio. Un resumen breve es lo apropiado: **no amerita mapeo profundo**.

---

# root-business-feature-flags
> Versión: (varios) | Última actualización: 12-07-2026

**Feature flags del canal business/corporativo** (config). Repo de configuración de feature flags por ambiente (`prod`, `qa`, `stage`, `tsts`) para el canal B2B. Define qué features están activas en cada entorno del ecosistema business.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Stack / Notas
- **Config por ambiente** (prod/qa/stage/tsts). Flags del canal corporativo; consumido por los shells `business-*`. Complementa a `util-feature-flags`.
