# 🚨 CÓDIGO EN PHP — NO MAPEADO AUTOMÁTICAMENTE

> El mapeo automático (`sky-map-subsystem`) lee **JS / TS / Python / Vue**. Este repo está en **PHP**, fuera de ese alcance, por eso no se generó documentación profunda. Requiere mapeo manual.

---

# rebooking-ms
> Versión: (varios) | Última actualización: 12-07-2026

**MS de rebooking** (reacomodo de pasajeros) — **PHP / Laravel**. Gestiona el reacomodo de reservas ante cambios/cancelaciones de vuelos. Es una de las pocas piezas del ecosistema en PHP; integra con Sabre vía **SOAP** para reejecutar las reservas afectadas.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Stack / Notas
- **PHP 8 + Laravel** (framework, sanctum, guzzle, `ricorocks/soap`). Estructura Laravel estándar (`app/Http`, `Models`, `Console`, `artisan`). Integra Sabre por SOAP. Ver [flujo-afectaciones.md](../../../../flujos/flujo-afectaciones.md).
