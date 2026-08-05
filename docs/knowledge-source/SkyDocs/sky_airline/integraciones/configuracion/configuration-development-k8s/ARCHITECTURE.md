# 🚨 REPO DE INFRAESTRUCTURA / CONFIGURACIÓN — SIN CÓDIGO DE APLICACIÓN

> Este repo es **infra / configuración** (YAML/Helm, CI templates, secretos, registries o plantillas), no un servicio con lógica de negocio. Un resumen breve es lo apropiado: **no amerita mapeo profundo**.

---

# configuration-development-k8s
> Versión: (infra/varios) | Última actualización: 12-07-2026

**Configuración Kubernetes — ambiente development**. Manifiestos/valores de configuración (ConfigMaps, Secrets, deployments) de todos los microservicios del ecosistema para el entorno **development**. Fuente de verdad de URLs, nombres de BD, exchanges y credenciales por servicio en ese ambiente.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Stack / Notas
- **Infra** (k8s config, ambiente development). YAML por servicio. ⚠️ Contiene secretos — no copiar material sensible. Uno de los 5 repos `configuration-<env>-k8s`.
