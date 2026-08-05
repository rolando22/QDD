# app-business-passengers
> Versión: 1.4.0 | Última actualización: 14-07-2026

Microfrontend de **gestión de pasajeros frecuentes** de la cuenta empresa en el portal Business/Corporativo de Sky. Permite al administrador de la empresa listar, agregar (individual) y **eliminar en lote** los pasajeros frecuentes/viajeros habituales de la organización, para agilizar futuras reservas corporativas. Es un MFE `app-business-*` montado en el shell del portal empresas.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del portal empresas (single-spa), tras `app-business-login`.
- **Yo llamo (HTTP)**:
  - `business-passengers` (`VUE_APP_BUSINESS_PASSENGERS_BASEURL`, subscription key) — `GET /frequent-passengers`, `POST /frequent-passengers`, `DELETE /frequent-passengers/bulk` (scoped por `businessId`).
- **Auth**: token de sesión del shell (`$token`, `$business`).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| MFE | **single-spa** (`@skyairline/app-business-passengers`, import-map) |
| HTTP | Axios (`api/business-passengers`) vía APIM |

---

## Endpoints consumidos

| Método | Endpoint | Uso |
|--------|----------|-----|
| `GET` | `/frequent-passengers` | Listar pasajeros frecuentes de la empresa |
| `POST` | `/frequent-passengers` | Agregar un pasajero frecuente |
| `DELETE` | `/frequent-passengers/bulk` | Eliminar varios pasajeros frecuentes |

---

## Estructura principal

```
src/
├── api/business-passengers/   # GET/POST /frequent-passengers, DELETE /bulk
├── components/
│   ├── AddFrequentPassengerDrawer.vue
│   └── AddFrequentPassengerDrawer{Success,Error,DuplicateError,SuccessUpdate}.vue
```

---

## Flujo principal

```
1. Shell monta el MFE (empresa autenticada, businessId en contexto)
2. Lista pasajeros frecuentes (GET /frequent-passengers)
3. Agrega (AddFrequentPassengerDrawer → POST /frequent-passengers)
4. Elimina selección (DELETE /frequent-passengers/bulk)
```

---

## Notas especiales

- **Pasajeros frecuentes, no "pasajeros del flujo de compra"**: gestiona el maestro de viajeros habituales de la empresa (con delete en lote). Corrige el doc previo.
- Scoped por `businessId` (multi-empresa). Familia `app-business-*`.
