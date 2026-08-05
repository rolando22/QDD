# app-public-market-header
> Versión: 1.0.11 | Última actualización: 14-07-2026

Microfrontend de la **cabecera del portal de Mercado Público** (compras del Estado, Chile) de Sky. Provee el encabezado con accesos y **redirecciones** a los destinos del ecosistema desde el contexto de mercado público: portal de mercado público, **check-in** y el sitio de Sky Airline. Es la variante "public market" del header business (mismo patrón que `app-business-header`).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del portal de mercado público (single-spa), como header persistente.
- **Yo llamo (HTTP)**:
  - `business-redirection` (`VUE_APP_BUSINESS_REDIRECTION_BASE_URI`, subscription key) — resuelve los enlaces/redirecciones.
- **Redirige a** (URIs de config): mercado público (`VUE_APP_REDIRECT_PUBLIC_MARKET_URI`), check-in (`VUE_APP_CHECK_IN_ROOT_URI`), business root (`VUE_APP_BUSINESS_ROOT_URI`), Sky Airline (`VUE_APP_API_SKYAIRLINE_BASE_URI`).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| MFE | **single-spa** (`@skyairline/app-public-market-header`, import-map) |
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
1. Shell del portal mercado público monta el header
2. business-redirection resuelve los enlaces por entorno
3. El usuario navega a mercado público / check-in / business / skyairline.com
```

---

## Notas especiales

- **Gemelo de `app-business-header`**: mismo patrón (business-redirection + URIs), adaptado al canal mercado público (agrega `REDIRECT_PUBLIC_MARKET_URI`).
- Header ligero de navegación, sin lógica de negocio.
- Familia mercado público: `app-public-market-home`, `app-public-market-header`, `app-public-market-declaration`.
