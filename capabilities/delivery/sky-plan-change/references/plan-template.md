# Plan de cambio multi-repositorio: [descripción]

## Resultado esperado

[Comportamiento requerido y criterios observables que demostrarán el resultado.]

## Alcance

### Incluido

- [Comportamiento, vertical y ambiente incluidos.]

### Fuera de alcance

- [Comportamiento excluido o `Ninguno confirmado`.]

### Supuestos

- [Supuesto razonable que no requiere pausa.]

## Repositorios afectados

- [ ] `[repo]` — [responsabilidad y motivo]
- [ ] `[repo]` — [responsabilidad y motivo]

## Análisis de impacto

- **Tipo de cambio**: Breaking | Non-breaking | Internal
- **Componentes afectados**: API | Messaging | Model | Persistence | UI | Config
- **Dependencias y orden**: [qué debe cambiar o desplegarse primero]
- **Compatibilidad**: [estrategia demostrada por productor y consumidor]
- **Origen del comportamiento**: [historia Git relevante o `No aplica`]
- **Decisión de fallback**: [ninguno | autorización DoR/usuario exacta y contrato protegido]
- **Datos/migración**: [impacto, compatibilidad y reversibilidad o `No aplica`]
- **Requisitos no funcionales**: [performance, seguridad, escalabilidad, idempotencia o `No aplica`]
- **Monitoreo/alertas**: [señales, logger institucional, nivel y correladores; nunca `console.log`]

## Prerrequisitos y configuración

| Variable/dependencia | Propósito | Registro/configuración | Repositorio/archivo | Estado |
| --- | --- | --- | --- | --- |
| `[VARIABLE]` | [uso] | [.env.example/config-server/vault/runtime] | `[repo:path]` | Confirmado / Faltante |

## Contratos

| Productor | Payload/valor | Routing/binding o endpoint | Consumidor | Persistencia | Efecto observable | Estado |
| --- | --- | --- | --- | --- | --- | --- |
| `[repo:symbol]` | `[field/event]` | `[route/key/binding]` | `[repo:symbol]` | `[collection/table/none]` | [resultado] | Confirmado / Inferencia / Faltante |

### Condiciones de compatibilidad

- [Condición que bloquea o habilita cada frontera.]

## Plan de ejecución

### Fase 1: [nombre]

- [ ] **Repositorio**: `[repo]`
  - **Paso**: `[ID estable] — [título]`
  - **Acción**: Crear / Modificar / Eliminar
  - **Ruta física exacta**: `[path/to/file.ts]`
  - **Símbolo/detalles**: [endpoint, DTO, schema, evento, UI o índice]
  - **Cambio**: [descripción específica; cualquier código se incluye sólo como diff unificado]
  - **Motivo**: [por qué]
  - **Manejo de errores**: [cortar flujo / log-y-continuar / retry + backoff / timeout / DLX / No aplica]
  - **Dependencia**: [paso previo o `Ninguna`]
  - **Complejidad**: Baja / Media / Alta
  - **Responsable sugerido**: [rol/equipo evidenciado o `No confirmado`]
  - **Compatibilidad**: [condición que debe preservar]
  - **Criterios de aceptación**: [condiciones verificables]
  - **Pruebas**: [casos focalizados]
  - **Monitoreo**: [logger/nivel/correladores/métrica/alerta o `No aplica`]
  - **Validación**: `[comando o verificación exacta]`

### Fase 2: [nombre]

- [ ] **Repositorio**: `[repo]`
  - **Paso**: `[ID estable] — [título]`
  - **Acción**: Crear / Modificar / Eliminar
  - **Ruta física exacta**: `[path/to/file.ts]`
  - **Símbolo/detalles**: [endpoint, DTO, schema, evento, UI o índice]
  - **Cambio**: [descripción específica; cualquier código se incluye sólo como diff unificado]
  - **Motivo**: [por qué]
  - **Manejo de errores**: [cortar flujo / log-y-continuar / retry + backoff / timeout / DLX / No aplica]
  - **Dependencia**: [fase/paso requerido]
  - **Complejidad**: Baja / Media / Alta
  - **Responsable sugerido**: [rol/equipo evidenciado o `No confirmado`]
  - **Compatibilidad**: [condición que debe preservar]
  - **Criterios de aceptación**: [condiciones verificables]
  - **Pruebas**: [casos focalizados]
  - **Monitoreo**: [logger/nivel/correladores/métrica/alerta o `No aplica`]
  - **Validación**: `[comando o verificación exacta]`

## Cambios de datos y schema

| Repositorio | Colección/tabla | Cambio de schema/validación | Índice | Migración/backfill | Estrategia zero-downtime/rollback |
| --- | --- | --- | --- | --- | --- |
| `[repo]` | [nombre o No aplica] | [campos/tipos/obligatoriedad] | [único/compuesto/TTL/No aplica] | [acción/No aplica] | [estrategia] |

## Cambios de API, eventos y contratos

| Productor | Endpoint/evento | Contrato tipado | Breaking | Versionado/compatibilidad |
| --- | --- | --- | :---: | --- |
| `[repo]` | [ruta/routing key] | [diff unificado con interfaces/DTO/validadores exactos] | Sí / No | [estrategia] |

Todo bloque de código de este plan usa exclusivamente formato diff unificado:

```diff
--- a/path/to/file.ts
+++ b/path/to/file.ts
 contexto existente
-línea eliminada
+línea agregada
```

### Fase final: validación consolidada

- [ ] Build/typecheck por repositorio.
- [ ] Lint/format check sólo sobre el alcance modificado.
- [ ] Pruebas unitarias y de contrato relacionadas.
- [ ] Smoke aplicable.
- [ ] Verificación productor → consumidor → efecto observable.
- [ ] Evidencia pendiente del ambiente de ejecución registrada.

## Orden de entrega

1. [Orden seguro de commit/MR.]
2. [Orden recomendado de merge/deploy; recomendación, no autorización.]

## Plan de rollback operacional

- **Disparador**: [señal observable]
- **Acción**: [revert/redeploy/config restoration]
- **Orden inverso**: [repos/config]
- **Verificación posterior**: [evidencia]

Este rollback es recuperación de release/deploy. No autoriza dejar un
comportamiento incorrecto accesible como fallback de runtime.

## Riesgos y bloqueos

- **Riesgo**: [impacto, probabilidad y mitigación]
- **Bloqueo**: [decisión material, autoridad irreversible o acceso indispensable; `Ninguno`]

## Evidencia

### Confirmado

- [Hecho con `repo/path:line`, config o evidencia directa.]

### Inferencia

- [Conclusión indirecta.]

### Faltante

- [Prueba necesaria y responsable.]
