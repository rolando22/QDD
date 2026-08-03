# skyin-finance-module
> Versión: (module) | Última actualización: 07-07-2026

Módulo de **backoffice de finanzas corporativas** (SKYIN). Librería Vue embebible
para la gestión financiera del canal B2B/empresas: administración de empresas,
mercado público y línea de crédito corporativa. Ver
[flujo-corporativo.md](../../../flujos/flujo-corporativo.md) y [flujo-backoffice-skyin.md](../../../flujos/flujo-backoffice-skyin.md).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN (finanzas corporativas)
- **Llamo a** (vía `api/`): `business-management`, `public-market-business`, `wallet-credit-line`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue |
| Package name | `@skyairline/skyin-corp-finance` |

---

## Estructura principal

```
src/
├── corp-finance-module.vue       # módulo raíz
├── components/  (RouterViewCard, ClearFormButton, ...)
├── api/
│   ├── business-management.ts · public-market-business.ts · wallet-credit-line.ts
```

---

## Capacidades

| Área | Backend |
|------|---------|
| Empresas | `business-management` |
| Mercado público | `public-market-business` |
| Línea de crédito | `wallet-credit-line-*` |

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/skyin-corp-finance
2. Navega (RouterViewCard) entre empresas / mercado público / crédito
3. api/* → consulta y gestiona las finanzas corporativas
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Frontend financiero del **canal corporativo**; complementa a `skyin-financial-module` (facturación general).
- Package name `@skyairline/skyin-corp-finance` (repo `skyin-finance-module`).
