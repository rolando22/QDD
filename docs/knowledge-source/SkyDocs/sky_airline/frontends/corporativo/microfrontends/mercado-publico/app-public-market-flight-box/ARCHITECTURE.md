# app-public-market-flight-box
> Versión: 1.0.7 | Última actualización: 07-07-2026

Microfrontend **buscador de vuelos (flight-box) del Mercado Público**. Es la caja
de búsqueda de vuelos adaptada al canal corporativo/licitaciones: el usuario elige
origen, destino, fechas y pasajeros para iniciar la búsqueda de compra estatal,
con las rutas, beneficios y redirecciones propias del mercado público.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell del Mercado Público (single-spa)
- **Llamo a** (vía `services/`): airports_routes, corporate_benefits_bl (beneficios corporativos), business_redirection (redirecciones), api
- **Siguiente paso**: dispara la búsqueda → `app-public-market-is-flight-selector`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 |
| MFE | single-spa-vue |
| Estado | Pinia |
| Utils | `@vueuse/core` |
| UI | `@ant-design/icons-vue` |
| i18n | vue-i18n |
| HTTP | Axios |
| Package name | `@skyairline/flight-box` (variante mercado público, v1.x) |

---

## Estructura principal (20 componentes)

```
src/
├── components/    # caja de búsqueda: origen/destino, fechas, pasajeros (~20 componentes)
├── services/
│   ├── airports_routes.js       # rutas disponibles
│   ├── corporate_benefits_bl.js # beneficios corporativos
│   ├── business_redirection.js  # redirecciones del portal B2B
│   ├── api.js · axios-client.js
```

---

## Servicios consumidos

| Servicio | Uso |
|----------|-----|
| `airports_routes` | Aeropuertos y rutas disponibles |
| `corporate_benefits_bl` | Beneficios corporativos aplicables |
| `business_redirection` | Redirecciones dentro del portal corporativo |

---

## Flujo principal

```
1. El shell PM monta el MFE (single-spa)
2. airports_routes → aeropuertos/rutas
3. corporate_benefits_bl → beneficios del cliente corporativo
4. Usuario elige origen/destino/fechas/pasajeros
5. Dispara la búsqueda → app-public-market-is-flight-selector
```

---

## Setup local

```bash
npm install
npm run serve
```

---

## Notas especiales

- Es la **variante mercado público** del `flight-box` de retail: agrega rutas/beneficios corporativos y redirecciones B2B.
- Comparte el package name `@skyairline/flight-box` pero es un repo/versión distinta (1.x vs el flight-box de retail).
