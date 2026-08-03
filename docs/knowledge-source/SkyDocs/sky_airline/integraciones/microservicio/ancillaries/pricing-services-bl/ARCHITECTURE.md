# pricing-services-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio del **pricing de servicios adicionales (ancillaries)**. Cotiza el precio
de los servicios (equipaje, asientos, mascotas, etc.) para una reserva, combinando el
catálogo de servicios, el tipo de aeronave, promocodes y el pricing dinámico. Es el
motor de precios de ancillaries del flujo de venta.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de venta/servicios (HTTP `/pricing/services`)
- **Llamo a**: `aircraft-type`, `promocode`, `flight-services-shop`, `pricing-services-dynamic-ms`

---

## Stack

- Runtime: Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `pricing-services` | `POST /pricing/services` | Cotiza el precio de los servicios adicionales |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/pricing/services` | Pricing de ancillaries |

---

## Dependencias externas (HTTP)

| Servicio | Uso |
|----------|-----|
| `aircraft-type` | Tipo de aeronave (afecta disponibilidad/precio) |
| `promocode` | Descuentos |
| `flight-services-shop` | Catálogo de servicios |
| `pricing-services-dynamic-ms` | Pricing dinámico |

---

## Flujo principal

```
1. Venta → POST /pricing/services (reserva/servicios)
2. combina catálogo + aircraft-type + promocode + dinámico
3. devuelve precios de ancillaries
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Motor de precios de **ancillaries**; par con `pricing-services-dynamic-ms` (pricing dinámico). Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
