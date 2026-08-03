# propensity-models-anc-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **modelos de propensión de ancillaries**. Usa modelos (ML) de
propensión para decidir qué servicios/bundles ofrecer o preseleccionar a cada pasajero
(forced selection), maximizando la conversión de ancillaries. Es la inteligencia de
recomendación de servicios del flujo de venta.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de venta/servicios (HTTP `/forcedSelection/ancillaries`, `/forcedSelection/bundles`)
- **Llamo a**: modelo de propensión (`propensity.client`)

---

## Stack

- Runtime: Node.js + NestJS · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `ancillary-propensity` | Propensión por servicio |
| `bundle-propensity` / `persist-bundle-propensity` | Propensión por bundle |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/forcedSelection/ancillaries` | Preselección de servicios por propensión |
| `POST` | `/forcedSelection/bundles` | Preselección de bundles |

---

## Flujo principal

```
1. Venta → POST /forcedSelection/ancillaries (contexto del pasajero)
2. propensity.client → score del modelo ML
3. devuelve la preselección/recomendación
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- **Recomendación por ML** (propensión) para maximizar venta de ancillaries/bundles. Alimenta la "forced selection" del flujo de venta. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).
