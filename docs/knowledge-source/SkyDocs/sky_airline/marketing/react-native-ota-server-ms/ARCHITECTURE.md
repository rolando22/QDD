# react-native-ota-server-ms
> Versión: CodePush Server standalone | Última actualización: 14-07-2026

Servidor **OTA (Over-The-Air)** para la app móvil React Native de Sky. Es la **versión standalone del CodePush Server de Microsoft App Center** (retirado en 03/2025), desplegada por Sky para publicar actualizaciones de bundle (JS/HTML/CSS/imágenes) directamente a los dispositivos sin pasar por App Store / Play Store. La app RN consulta este servidor con el SDK `react-native-code-push` para descargar la última versión disponible por deployment (Production/Staging).

> ⚠️ Código **vendored de terceros** (Microsoft CodePush Server open source), adaptado por Sky. No sigue las convenciones internas (`sky-map-subsystem`, hexagonal, etc.).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por**: la **app móvil React Native de Sky** (`sky-app`) vía SDK `react-native-code-push` (endpoints de *acquisition*).
- **Usado por**: desarrolladores/CI vía el **CLI** (`cli/`) y la API de *management* para publicar deployments.
- **Almacenamiento**: **Azure Blob Storage** (`api/script/storage/azure-storage.ts`) para los paquetes/bundles.

---

---

## Stack

- Runtime: **Node.js + Express** (CodePush Server standalone, compatible con `react-native-code-push`)
- Almacenamiento: **Azure Blob Storage** (bundles/paquetes por deployment)
- Dos componentes: **`api/`** (servidor) y **`cli/`** (herramienta de publicación)

---

## HTTP API

### Acquisition (consumida por la app)
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/updateCheck` · `/v0.1/public/codepush/update_check` | La app pregunta si hay update |
| `POST` | `/reportStatus/deploy` · `/v0.1/public/codepush/report_status/deploy` | Reporte de instalación |
| `POST` | `/reportStatus/download` · `/v0.1/public/codepush/report_status/download` | Reporte de descarga |
| `GET` | `/health` | Healthcheck |

### Management (consola / CLI)
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/account` | Cuenta |
| `GET/POST` | `/accessKeys` · `/accessKeys/:name` | Tokens de acceso |
| `GET/POST` | `/apps` · `/apps/:appName` | Apps registradas |
| `POST` | `/apps/:appName/transfer/:email` · `/collaborators/:email` | Transferencia / colaboradores |
| `GET/POST` | `/apps/:appName/deployments` · `/deployments/:deploymentName` | Deployments (Production/Staging) |

---

## Flujo principal (OTA)

```
1. Dev publica un nuevo bundle → CLI/management → sube a Azure Blob (deployment Staging/Production)
2. App RN arranca → GET /updateCheck (con label/version actual)
3. Si hay update → descarga el bundle → reportStatus/download
4. App aplica el update → reportStatus/deploy
```

---

## Notas especiales

- **Fork de terceros**: mantener sincronía con el upstream de Microsoft CodePush Server. No aplicar aquí las guías internas de arquitectura.
- **Ubicado en `marketing/`** en el índice, pero funcionalmente es **infra de la app móvil** (`sky-app`) — considerar recategorizar.
- Almacena bundles en Azure Blob; los deployments (Production/Staging) definen a qué usuarios llega cada versión.
