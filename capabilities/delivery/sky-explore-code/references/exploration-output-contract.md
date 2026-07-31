# Exploration Output Contract

Select the one structure that matches the question. User-facing prose is in
neutral Spanish, but preserve code identifiers and paths exactly. Every
confirmed code claim includes repository-relative `file:line` evidence.

## Where

Use for “where is X?”:

````markdown
## Ubicación: <ComponentName>

### Definición
- **Archivo**: `path/to/file.ts:123`
- **Tipo**: Class | Function | Interface | Type | Const
- **Exportado**: Sí | No

### Vista previa
```typescript
<small relevant excerpt>
```

### Archivos relacionados
- Pruebas: `path/to/file.spec.ts:line`
- Tipos: `path/to/types.ts:line`
- Mocks/fixtures: `path/to/mocks.ts:line`

### Confirmado
- <direct evidence>

### Inferencia
- <inference or `Ninguna`>

### Faltante
- <unverified evidence or `Nada para responder la pregunta`>
````

## How

Use for “how does X work?”:

````markdown
## Cómo funciona <Feature>

### Resumen
<2-3 sentence explanation>

### Componentes involucrados
1. `<ComponentA>` — <responsibility> (`path/to/file.ts:line`)
2. `<ComponentB>` — <responsibility> (`path/to/file.ts:line`)

### Flujo paso a paso
1. **<Step>**
   - Ubicación: `path/to/file.ts:line`
   - Comportamiento: <what happens>

### Diagrama
<Mermaid only for 3+ components, async messaging, branching state, or cross-repo flow>

### Archivos clave
- `path/to/file.ts:line` — <purpose>

### Patrones relacionados
- <pattern or convention>

### Confirmado
- <direct evidence>

### Inferencia
- <inference or `Ninguna`>

### Faltante
- <unverified hop or `Nada para responder la pregunta`>
````

Omit `### Diagrama` when the conditional diagram gate does not apply.

## Dependencies

Use for “what does X use?” or “who uses X?”:

````markdown
## Dependencias de <Component>

### Dependencias directas (<count>)
| Dependencia | Tipo | Ubicación | Propósito |
| --- | --- | --- | --- |
| `<Dependency>` | Class | `path/to/file.ts:line` | <purpose> |

### Dependencias inversas (<count>)
| Usado por | Tipo | Ubicación |
| --- | --- | --- |
| `<Consumer>` | Class | `path/to/file.ts:line` |

### Dependencias externas (<count>)
| Servicio | Protocolo | Propósito | Evidencia |
| --- | --- | --- | --- |
| `<service>` | HTTP | <purpose> | `path/to/file.ts:line` |

### Persistencia
- `<collection/table>` — <usage and `file:line`, or `No aplica`>

### Confirmado
- <direct evidence>

### Inferencia
- <inference or `Ninguna`>

### Faltante
- <unverified dependency or `Nada para responder la pregunta`>
````

Do not claim that an external service, persistence surface, or reverse
dependency exists from naming alone. Put plausible but indirect relationships
under `Inferencia`, and missing consumer/runtime evidence under `Faltante`.
