# fare-inventory-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **inventario de tarifas** pensada para el fares-shop (tarifas por fecha y
por rango), pero en su estado actual conserva scaffold de la plantilla base (auth/user CRUD +
jsonplaceholder), con `get-api-fares-shop` como funcionalidad propia. Documentado según su
estado real.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Dominio**: ventas (tarifas)
- **Llamo a**: inventory-flights

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `get-api-fares-shop` / `get-api-fares-shop-by-daterange` | Fares-shop (fecha / rango) |
| `get-user` / `create-user` / ... | Scaffold de plantilla |

---

## Problemas detectados
| Prioridad | Problema | Sugerencia |
|-----------|----------|------------|
| Media | Scaffold de plantilla (auth/user + jsonplaceholder) sobre la funcionalidad de fares | Limpiar scaffold |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Funcionalidad de **fares-shop** (fecha/rango) sobre scaffold. Solapa con `fare-quote-ms`/`fare-quote-range-ms` y `inventory-fares-bff` — verificar vigencia.
