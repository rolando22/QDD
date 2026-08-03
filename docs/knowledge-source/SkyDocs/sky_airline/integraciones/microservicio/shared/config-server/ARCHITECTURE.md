# 🚨 REPO DE INFRAESTRUCTURA / CONFIGURACIÓN — SIN CÓDIGO DE APLICACIÓN

> Este repo es **infra / configuración** (YAML/Helm, CI templates, secretos, registries o plantillas), no un servicio con lógica de negocio. Un resumen breve es lo apropiado: **no amerita mapeo profundo**.

---

# config-server
> Versión: (varios) | Última actualización: 12-07-2026

**Config Server** — **Java / Spring Cloud Config**. Servidor central de configuración: expone la configuración de los servicios (por ambiente) de forma centralizada, al estilo Spring Cloud Config. Es una pieza de infraestructura de configuración del ecosistema (complementa a los `configuration-*-k8s`).

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Stack / Notas
- **Java + Gradle** (Spring Boot, `spring-cloud-config-server`). `src/main/java`, k8s. Servidor de configuración centralizada.
