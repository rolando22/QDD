# pricing-bundles-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio del **pricing de bundles** (paquetes de servicios). Cotiza el precio de
los bundles disponibles para una reserva y genera/consulta el bundle por hash,
combinando inventario, carrito y ajustes de tarifa. Es el motor de precios de los
paquetes ofrecidos en la venta.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `is-flight-selector`, flujos de venta (HTTP `/v1/pricing/bundles`, `/v1/pricing/bundleByHash`)
- **Llamo a**: `shopping-cart-ms`, `inventory-ms`, `rates-inhibition`, `adjust-fares-shop`

---

## Stack

- Runtime: Node.js + NestJS · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `pricing-bundle` | Cotiza el bundle |
| `hashing` | Genera/consulta bundle por hash |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/pricing/bundles` | Pricing de bundles |
| `GET`  | `/v1/pricing/bundleByHash` | Bundle por hash |

---

## Flujo principal

```
1. is-flight-selector → POST /v1/pricing/bundles
2. inventory + adjust-fares → arma y cotiza los bundles
3. devuelve bundles con precio (+ hash)
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Motor de precios de **bundles**; usa hash para cachear/identificar la oferta. Relacionado con `app-dynamic-bundles-deployment-module` (config de bundles). Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
