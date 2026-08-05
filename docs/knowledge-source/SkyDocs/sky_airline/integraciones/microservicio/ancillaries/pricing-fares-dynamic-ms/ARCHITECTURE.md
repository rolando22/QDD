# pricing-fares-dynamic-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **pricing dinámico de tarifas de vuelo**. Calcula el ajuste dinámico
de la tarifa según reglas de revenue management, para que `pricingfares-bl` aplique el
precio final. Es la pieza de pricing dinámico del vuelo.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `pricingfares-bl` (HTTP `/pricing/fares/dynamic`)
- **Llamo a**: motor de pricing dinámico (`dynamic-fares.client`)

---

## Stack

- Runtime: Node.js + NestJS · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `dynamic-fares` | `POST /pricing/fares/dynamic` | Ajuste dinámico de la tarifa |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/pricing/fares/dynamic` | Pricing dinámico de tarifas |

---

## Flujo principal

```
1. pricingfares-bl → POST /pricing/fares/dynamic
2. dynamic-fares → ajuste de precio
3. devuelve la tarifa dinámica
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- **Pricing dinámico de vuelo** (revenue management). Par con `pricing-fares-dynamic-ms` ↔ `pricingfares-bl`.
