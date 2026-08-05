# 🚨 REPO DE INFRAESTRUCTURA / CONFIGURACIÓN — SIN CÓDIGO DE APLICACIÓN

> Este repo es **infra / configuración** (YAML/Helm, CI templates, secretos, registries o plantillas), no un servicio con lógica de negocio. Un resumen breve es lo apropiado: **no amerita mapeo profundo**.

---

# availability
> Versión: (varios) | Última actualización: 07-07-2026

**Shell / root-config de disponibilidad de ancillaries**. Contenedor single-spa que monta los MFEs de disponibilidad de servicios y asientos (`ancillaries-mfe`, `seats-mfe`) + navbar/settings. Es el shell del área de disponibilidad de ancillaries.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Stack / Notas
- **single-spa** shell. Orquesta `ancillaries-mfe`, `seats-mfe`. Ver [flujo-compra.md](../../../flujos/flujo-compra.md).
