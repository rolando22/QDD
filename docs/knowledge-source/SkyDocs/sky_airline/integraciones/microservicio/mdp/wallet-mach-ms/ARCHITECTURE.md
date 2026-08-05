# wallet-mach-ms
> Versión: — (sin releases) | Última actualización: 07-07-2026

**Repositorio stub / vacío.** Reservado para ser el microservicio de integración
con **MACH** (billetera digital de BCI, Chile), pero por ahora solo contiene el
`README.md`. No tiene código ni configuración de aplicación todavía.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Estado actual

| Aspecto | Estado |
|---------|--------|
| Código fuente (`src/`) | ❌ No existe |
| `package.json` | ❌ No existe |
| HTTP API / RabbitMQ / MongoDB | ❌ Ninguno |
| Único contenido | `README.md` |

---

## Posición esperada en el sistema

- **Dominio**: `integraciones/microservicio/mdp`
- **Propósito previsto**: pasarela de pago **MACH** (billetera BCI, Chile)
- **Ya referenciado**: `wallet-monitor-bl` y `wallet-refund-bl` incluyen un cliente `mach-ms` — el consumidor existe, pero el MS aún no está desarrollado.

---

## Próximos pasos sugeridos

- Al incorporarse código, re-ejecutar `sky-map-subsystem` para regenerar este documento con endpoints y flujo reales (previsiblemente `create/order`, `settle/order`, `refund`, siguiendo el patrón del resto de gateways).

---

## Notas especiales

- Es un **placeholder**: el resto del ecosistema ya lo contempla como pasarela, pero la implementación está pendiente.
