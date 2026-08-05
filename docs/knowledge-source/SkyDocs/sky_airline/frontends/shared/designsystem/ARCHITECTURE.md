# designsystem
> Versión: 3.11.0 | Última actualización: 07-07-2026

**Design System** de Sky: la librería de componentes UI Vue 3 compartida por
todos los microfrontends del ecosistema. Provee ~150 componentes reutilizables
(botones, cards, formularios, calendarios, modales, componentes de vuelo/tarifas,
carrito, etc.) con estilos, tokens SCSS, composables e i18n, documentados en
Storybook. Es la base visual transversal: casi todos los MFEs la consumen como
`@skyairline/designsystem`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: prácticamente todos los MFEs de venta/servicios (`is-flight-selector`, `initial-sale`, `mmb-exchange`, `app-retail-*`, `passenger-detail`, `app-shopping-cart`, etc.)
- **No llama a servicios**: es una librería de presentación pura, sin lógica de negocio ni HTTP
- **Publicada como**: paquete npm `@skyairline/designsystem` (import-map compartido del shell)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 (SFC) |
| UI base | ant-design-vue + `@ant-design/icons-vue` |
| Animación | vue3-lottie |
| i18n | vue-i18n |
| Docs | Storybook (`@storybook/vue3`) |
| Build | vue-cli-service (`@vue/cli-service`) |
| Package name | `@skyairline/designsystem` |

---

## Estructura principal

```
src/
├── index.js          # barrel: exporta cada componente (export { default as X } ...)
├── components/       # ~150 componentes .vue (228 archivos .vue en total)
│   ├── Button/ · ButtonIcon/ · ButtonLink/ · ButtonGroup/
│   ├── Card/ · CardFlight/ · CardFlightExchange/ · Cards/ ...
│   ├── Calendar/ · DatePicker/ · DateCarousel/ · TextFieldCalendar/
│   ├── SuperForm/ · StructureForm/ · TextField/ · Checkbox/ · RadioButton/
│   ├── Modal/ · ModalAddService/ · Drawer/ · Toast/ · Alert/ · Tooltip/
│   ├── SearchBox*/ · FlightStatus/ · Itinerary/ · TableItinerary/
│   ├── Cart/ · SectionCart/ · FooterShoppingCart/ · PromoCode/ ...
│   └── icons/
├── composables/      # useScreen (responsive), index
├── scss/             # tokens, variables, mixins de estilo
├── common/ · utils/ · lang/ · assets/
└── stories/          # Storybook
```

---

## Catálogo de componentes (categorías)

| Categoría | Ejemplos |
|-----------|----------|
| Acciones | `Button`, `ButtonIcon`, `ButtonLink`, `ButtonGroup`, `TextButton`, `Chips` |
| Formularios | `SuperForm`, `StructureForm`, `TextField`, `TextFieldCalendar`, `Checkbox`, `RadioButton`, `SwitchToogle`, `Slider`, `PinCode`, `UploadFile`, `SelectNumber` |
| Fechas | `Calendar`, `DatePicker`, `DateCarousel`, `DaysCarousel`, `DateInput`, `SimpleDate` |
| Vuelos / tarifas | `CardFlight`, `CardsFlights`, `CardFlightExchange`, `FlightStatus`, `FlightSchedule`, `Itinerary`, `TableItinerary`, `Rates`, `RatePrice`, `AdminFlight`, `SearchBoxExchange` |
| Búsqueda | `SearchBoxBase`, `SearchBoxOriginDestination`, `SearchBoxPassengers`, `SearchInput` |
| Carrito / precios | `Cart`, `SectionCart`, `CardStretchCart`, `FooterShoppingCart`, `PromoCode`, `PromoCodeCart`, `Total`, `SubTotal`, `Price` |
| Overlays | `Modal`, `ModalAdd`, `ModalAddService`, `ModalInformation`, `ModalPassenger`, `Drawer`, `AncillariesDrawer`, `Toast`, `Tooltip`, `Popover` |
| Layout / navegación | `Layout`, `ModularLayout`, `Grid`, `Section`, `TopBar`, `Breadcrumb`, `Tabs`, `Stepper`, `StepperLine`, `Accordion`, `NavigationCard`, `LandingNavigationMenu` |
| Feedback / data | `Alert`, `Badge`, `Skeleton`, `Avatar`, `Label`, `Divider`, `Table`, `Timeline*`, `Hero`, `Feature` |
| Ancillaries / pasajeros | `Ancillary`, `AncillarySummary`, `AncillaryImage`, `PassengerInformation`, `PassengerCheck`, `CardPassengerInfo`, `SectionBaggage`, `InfoSeat` |

> Lista completa exportada: `src/index.js`.

---

## Composables

| Composable | Uso |
|-----------|-----|
| `useScreen` | Detección de breakpoint / responsive para los componentes |

---

## Flujo principal

```
1. Un MFE importa componentes: import { Button, CardFlight } from '@skyairline/designsystem'
2. Los componentes traen su estilo (scss/tokens) e i18n (vue-i18n)
3. Storybook documenta y prueba cada componente de forma aislada
4. Cambios se publican como nueva versión del paquete → los MFEs actualizan el import-map
```

---

## Setup local

```bash
npm install
npm run storybook     # documentación interactiva de componentes
npm run build         # build de la librería
```

---

## Notas especiales

- **Alto impacto transversal**: un cambio incompatible en un componente puede romper múltiples MFEs a la vez. Versionar con cuidado (semver).
- El nombre del repo/paquete existe también como `util-desing-system` (con el typo "desing") para utilidades single-spa; **no confundir** con este `designsystem`.
