# ancillaries-successful
> Versión: 1.5.0 | Última actualización: 14-07-2026

Microfrontend de la **pantalla de éxito posterior a la compra de servicios adicionales (ancillaries)** en el canal business/corporativo. Confirma al usuario que la compra fue exitosa, registra la analítica del evento y lo **redirige** al destino correspondiente (p. ej. "mis viajes pagados" del portal business). Consume el registry de la orden y el store de negocio.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del flujo de compra de ancillaries (single-spa).
- **Yo llamo (HTTP)** — vía APIM (`VUE_APP_API_MANAGEMENT_URI`, subscription key):
  - `registry` (`api/registry`) — datos de la orden/registro de compra
  - `business-store` / `login-store` — contexto business/sesión
- **Redirige a**: `VUE_APP_BUSINESS_TRAVELS_PAID` / `VUE_APP_BUSINESS_ROOT_URI` (post-confirmación).
- **Analítica**: `utils/analytics.js`.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| MFE | **single-spa** (`@skyairline/ancillaries-successful`) |
| HTTP | Axios (`api/registry`, `business-store`, `login-store`) vía APIM |
| Analítica | `utils/analytics.js` |

---

## Estructura principal

```
src/
├── AncillariesSuccessful.vue   # pantalla de éxito
├── api/
│   ├── registry/               # orden/registro
│   ├── business-store/ · login-store/
├── utils/                      # redirection, analytics, config
```

---

## Flujo principal

```
1. Tras el pago exitoso de ancillaries, el shell monta este MFE
2. Consulta el registry de la orden (confirma datos)
3. Registra analítica del éxito
4. Redirige a "mis viajes pagados" (VUE_APP_BUSINESS_TRAVELS_PAID)
```

---

## Notas especiales

- **Par de `ancillaries-error`**: pantalla de éxito vs. error del mismo flujo.
- Presentacional + redirección; la lógica de compra vive aguas arriba (`add-services-*`, pricing).
