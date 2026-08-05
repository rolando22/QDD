# skyops-md-config-module
> Versión: 1.0.18 | Última actualización: 14-07-2026

Microfrontend de **configuración (datos maestros de Config)** del backoffice operacional **SkyOps**. Permite el ABM de los **parámetros de configuración** del sistema operacional y la gestión de la **configuración por usuario**. Es un módulo `single-spa` transversal del shell de SkyOps.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell/root-config de **SkyOps** (single-spa). `baseURL` + `X-API-Key` inyectadas.
- **Yo llamo (HTTP)** (`requests.ts`):
  - `/v1/config/find`, `/create`, `/update`, `/delete` — ABM de parámetros de configuración
  - `/v1/user/config` — configuración específica del usuario
- **Impacto**: los parámetros que administra son consumidos por el resto de módulos `skyops-*`.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| MFE | **single-spa** (`@skyairline/skyops-md-config-module`, publicable) |
| HTTP | Axios — cliente compartido (baseURL + `X-API-Key` inyectados) |

---

## Endpoints consumidos

| Endpoint | Uso |
|----------|-----|
| `POST /v1/config/find` | Listar parámetros de configuración |
| `POST /v1/config/create` · `/update` · `/delete` | ABM de parámetros |
| `GET /v1/user/config` | Configuración del usuario |

---

## Estructura principal

```
src/lib-components/
├── api/
│   ├── client.ts
│   └── requests.ts       # ABM /v1/config + /v1/user/config
├── store/ · views/ · components/ · lang/
```

---

## Flujo principal

```
1. El shell de SkyOps monta el MFE (baseURL + X-API-Key)
2. Lista parámetros de configuración (/v1/config/find)
3. Crea/edita/elimina parámetros (/v1/config/create|update|delete)
4. Los cambios de config afectan a los demás módulos skyops-*
```

---

## Notas especiales

- **Config transversal**: administra los parámetros que consumen los otros módulos `skyops-*`; cambios aquí tienen impacto amplio.
- **Config inyectada por el shell** (sin `.env` propio). Familia `skyops-md-*`.
