# skyin-corp-benefits-module
> Versión: (module) | Última actualización: 07-07-2026

Módulo de **backoffice de beneficios corporativos** (SKYIN). Librería Vue embebible
para administrar los beneficios/descuentos que aplican a las empresas cliente:
listarlos, asignarlos, auditar cambios y relacionarlos con rutas y tarifas. Ver
[flujo-corporativo.md](../../../flujos/flujo-corporativo.md).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN (comercial corporativo)
- **Llamo a** (vía `api/`): `corp-benefits-bl`, `aeropath` (rutas), `shopping-fares` (tarifas), `corp-gateway`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue + vue-good-table |
| Package name | `@skyairline/skyin-corp-benefits` |

---

## Estructura principal

```
src/
├── corp-benefits-module.vue
├── components/
│   ├── ListBenefits.vue · BenefitListTable.vue · SelectBenefitTableModal.vue
│   ├── AuditTable.vue · RouterViewCard.vue
├── api/
│   ├── corp-benefits-bl.ts · aeropath.ts · shopping-fares.ts · corp-gateway.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Beneficios | Listar/asignar beneficios corporativos (`corp-benefits-bl`) |
| Rutas/tarifas | Relacionar con rutas (`aeropath`) y tarifas (`shopping-fares`) |
| Auditoría | Historial de cambios (`AuditTable`) |

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/skyin-corp-benefits
2. ListBenefits → beneficios existentes (corp-benefits-bl)
3. SelectBenefitTableModal → asigna a empresa/ruta/tarifa
4. AuditTable → auditoría de cambios
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Se relaciona con `incentives-engine` (motor de beneficios/descuentos B2C) — aquí es la cara **corporativa**.
- Herramienta interna (SKYIN).
