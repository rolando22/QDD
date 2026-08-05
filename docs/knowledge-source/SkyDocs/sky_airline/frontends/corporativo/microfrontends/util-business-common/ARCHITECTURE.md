# util-business-common
> Version: 0.6.0 | Ultima actualizacion: 06-05-2026

Libreria compartida para MFEs corporativos que centraliza utilidades de URL, homemarket, roles, formateo, mascara, parseo de JWT y un wrapper de Axios con evento de logout ante 401. No representa un flujo de negocio por si sola; estabiliza contratos pequeños usados por login, booking, wallet y payment front.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posicion en el sistema

- **Me llaman**: MFEs corporativos y payment front que importan `@skyairline/util-business-common`, por ejemplo `app-retail-payment-process` para `AxiosCustomInstance` y `getBaseRouteByCountry`.
- **Llamo a**: ninguno directamente; solo crea clientes Axios con el `baseURL` recibido por el consumidor.
- **Downstream de mi**: servicios HTTP llamados por los consumidores a traves de `AxiosCustomInstance`.

---


---

## Stack

| Componente | Tecnologia |
|------------|------------|
| Runtime | Browser module |
| MFE contract | single-spa/SystemJS package |
| HTTP | Axios 1.6.4 wrapper |
| Package name | `@skyairline/util-business-common` |

---

## Contrato exportado

| Export | Funcion funcional |
|--------|-------------------|
| `getHm(url)` | Extrae homemarket desde el path, default `chile`. |
| `getLanguage(url)` | Extrae idioma desde el path, default `es`. |
| `parseToken(token)` | Decodifica JWT en browser con `window.atob`. |
| `priceFilter(value, locale)` | Formatea monto con `Intl.NumberFormat`. |
| `mask(value, mask, extraTokens)` | Aplica mascaras de documento/telefono/codigo con tokens configurables. |
| `capitalize` / `capitalizePhrase` | Normaliza mayusculas/minusculas para labels. |
| `getBaseRouteByCountry(country)` | Devuelve `es/chile` o `es/peru`; default Chile. |
| `ROLES` / `getProfileLabel(role)` | Mapea roles corporate a labels de perfil. |
| `getCountrySlugFromPathname`, `isChile`, `isPeru` | Convierte path de homemarket a slug y booleanos. |
| `AxiosCustomInstance` | Crea instancia Axios con `baseURL`, headers, timeout y emision de evento en 401. |

---

## Flujo principal del wrapper HTTP

```mermaid
sequenceDiagram
    participant MFE as MFE consumidor
    participant Common as util-business-common
    participant API as Servicio HTTP
    participant Bus as util-business-events/mitt

    MFE->>Common: new AxiosCustomInstance(baseURL, headers, { mitt, type: LOGOUT })
    Common-->>MFE: axios instance
    MFE->>API: request con instancia
    API-->>Common: 401
    Common->>Bus: mitt.emit(LOGOUT)
    Common-->>MFE: Promise.reject(error)
```

---

## Notas especiales y riesgos

| Riesgo | Evidencia | Impacto |
|--------|----------|---------|
| `parseJwt` no valida token | Accede `token.split('.')[1]` y parsea JSON sin guardas. | Token vacio/malformado rompe al consumidor. |
| `hm` y `language` dependen de indices fijos del path | `hm` toma `splitUrl[2]`, `language` toma `splitUrl[1]`. | Rutas nuevas o mounts nested pueden inferir pais/idioma incorrecto. |
| `getBaseRouteByCountry` solo cubre CL/PE | Default a Chile para cualquier otro pais. | Corporate fuera CL/PE puede navegar a ruta incorrecta. |
| README generico y remote historico inconsistente | README menciona `integraciones/microservicio/corporativo`; remote actual apunta a `frontends/corporativo/microfrontends`. | Usar remote actual para SkyDocs y GitLab mirror. |
