# util-shopping-cart
> Versión: 1.6.0 | Última actualización: 07-07-2026

**Store compartido del carrito de compra** del flujo de venta. Módulo utility
single-spa que expone un store Pinia global (`flightInfoStore`) con el estado del
carrito: itinerario/vuelos, pasajeros, ancillaries y asientos seleccionados.
Permite que todos los MFEs del flujo de venta (selector de vuelos, servicios,
asientos, footer del carrito, checkout) compartan el mismo estado en runtime y se
comuniquen por eventos.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: los MFEs del flujo de venta (`is-flight-selector`, `footer-shopping-cart`, `seats-mfe`, `ancillaries-mfe`, `passenger-detail`, checkout) vía import-map
- **No llama a servicios**: es estado compartido (Pinia) + controladores de eventos
- **Persistencia**: `pinia-plugin-persistedstate`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Empaquetado | single-spa utility (`ts-config-single-spa`, `webpack-config-single-spa-ts`) |
| Estado | Pinia (+ `pinia-plugin-persistedstate`) |
| Package name | `@skyairline/util-shopping-cart` |

---

## Estructura principal

```
src/
├── skyairline-util-shopping-cart.ts     # entrypoint del módulo
├── infraestructure/
│   ├── store/index.ts                    # useGlobalStore('flightInfoStore')
│   └── dtos/                             # ancillaries, itinerary-parts, seats-store, passenger (url query params)
├── application-core/index.ts
└── user-interface/
    ├── events-controllers.ts             # emisión/escucha de eventos del carrito
    └── query-params-url.ts               # lectura de parámetros desde la URL
```

---

## Store: `useGlobalStore('flightInfoStore')`

Estado principal (por los DTOs): itinerario/partes de vuelo (`itinerary-parts`), ancillaries (`ancillaries`), asientos (`seats-store`), pasajeros (`url-query-params-passenger`). Persistido entre recargas.

---

## Flujo principal

```
1. Un MFE de venta hace System.import("@skyairline/util-shopping-cart")
2. useGlobalStore('flightInfoStore') → lee/escribe el estado del carrito
3. events-controllers sincroniza cambios entre MFEs (agregar servicio, elegir asiento, etc.)
4. query-params-url hidrata el estado desde la URL al montar
5. El carrito (persistido) fluye hasta el checkout
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Es el **estado central del flujo de venta**: `footer-shopping-cart` (UI) lo consume; `is-flight-selector`, `seats-mfe`, `ancillaries-mfe` lo escriben.
- Complementa a `util-sale-core` y `util-services-addition` (otras utils del flujo de venta ya documentadas).
