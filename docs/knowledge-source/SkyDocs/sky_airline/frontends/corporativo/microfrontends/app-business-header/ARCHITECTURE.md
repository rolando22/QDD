# app-business-header
> Versión: 1.6.0 | Última actualización: 14-07-2026

Microfrontend de la **cabecera pública/superior del portal Business/Corporativo** de Sky. Provee la barra de encabezado con accesos y **redirecciones** a los destinos del ecosistema Sky desde el contexto business: sitio corporativo, **check-in**, **estado de vuelo** y el sitio principal de Sky Airline. Es un MFE `app-business-*` liviano y transversal.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del portal empresas (single-spa), como header persistente.
- **Yo llamo (HTTP)**:
  - `business-redirection` (`VUE_APP_BUSINESS_REDIRECTION_BASE_URI`, subscription key) — resuelve las redirecciones/enlaces.
- **Redirige a** (URIs de config): sitio business (`VUE_APP_BUSINESS_ROOT_URI`), check-in (`VUE_APP_CHECK_IN_ROOT_URI`), estado de vuelo (`VUE_APP_FLIGHT_STATUS_URI`), Sky Airline (`VUE_APP_API_SKYAIRLINE_BASE_URI`).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| MFE | **single-spa** (`@skyairline/app-business-header`, import-map) |
| HTTP | Axios (`api/business-redirection`) |

---

## Estructura principal

```
src/
├── api/business-redirection/   # axios-instance + index (resuelve redirecciones)
├── components/                 # header + accesos
```

---

## Flujo principal

```
1. Shell monta el header del portal empresas
2. business-redirection resuelve los enlaces disponibles
3. El usuario navega a check-in / flight-status / sitio business / skyairline.com
```

---

## Notas especiales

- **Header ligero de redirección**: su función es navegación/encabezado, no lógica de negocio. Consume `business-redirection` para armar los links por entorno.
- Familia `app-business-*` (login, navbar, header, management, passengers).
