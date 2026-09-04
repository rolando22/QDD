# Cross-repository flow document contract

**Single destination**: `<flows-root>/<owner-domain>/<flow-id>.md`, where `<flows-root>` is resolved
through the package-relative paths declared in `SKILL.md`.

Use lowercase kebab-case for `<owner-domain>` and `<flow-id>`. One owner domain is the canonical
location even when several domains participate. Use `cross-domain` only when ownership cannot be
established. Never create a second canonical copy by repository, ticket, or participating domain.

Before writing, determine:

- `SKILL_NAME=sky-document-cross-repository-flow`
- `SKILL_VERSION=1.0.0`
- `LLM_MODEL=<exact model exposed by the session, or unknown-session-model>`
- the current branch/ref and commit SHA for every repository used as direct evidence
- the environment/config source when configuration participates in a claim

## Canonical structure

Keep the following order. Sections marked conditional are omitted when they do not apply; mandatory
sections are never renamed or replaced with an equivalent heading.

````markdown
---
type: cross-repository-flow
flow_id: <flow-id>
owner_domain: <owner-domain>
participating_domains:
  - <domain>
repositories:
  - <repository>
status: verified | draft | stale | blocked
last_verified: YYYY-MM-DD
---

# Flujo end-to-end — <nombre legible>

<Dos a cuatro líneas en lenguaje de negocio: inicio, resultado y por qué importa.>

## Trazabilidad del documento

- **Generado con**: `sky-document-cross-repository-flow`
- **Versión de la skill**: `1.0.0`
- **LLM**: `<modelo exacto de la sesión o unknown-session-model>`
- **Entrada**: `<evento, pantalla, endpoint o acción que inicia el flujo>`
- **Resultado esperado**: `<efecto de negocio observable>`

## Estado de la evidencia

| Estado | Alcance |
|---|---|
| Confirmado | <último salto confirmado o resumen> |
| Inferencia | <relaciones indirectas o ninguna> |
| Faltante | <primera evidencia necesaria o ninguna> |
| Contradicho | <evidencia en conflicto o ninguna> |

## Vista general

```mermaid
flowchart TD
    A["Entrada"] -->|"Confirmado"| B["Componente"]
    B -->|"Confirmado"| C["Resultado observable"]
```

## Alcance

- **Inicio**: <trigger exacto>
- **Fin**: <resultado observable exacto>
- **Incluye**: <ramas y contratos cubiertos>
- **No incluye**: <límites deliberados>

## Repositorios y roles

| Repositorio | Dominio | Rol en el flujo | Ref/SHA verificado |
|---|---|---|---|
| `<repo>` | `<dominio>` | <productor, consumidor, UI, persistencia, etc.> | `<ref>` / `<sha>` |

## Lectura por fases

### Fase 1 — <nombre orientado al resultado>

- **Entrada**: <dato o evento recibido>
- **Componente**: `<repo>` — `<path>:<símbolo o línea>`
- **Comportamiento**: <qué hace y por qué>
- **Salida**: <dato, evento, estado o navegación>
- **Evidencia**: `Confirmado | Inferencia | Faltante | Contradicho` — <base breve>

<!-- Repetir Fase N solo para cambios materiales de responsabilidad o contrato. -->

## Contratos entre componentes

### HTTP (condicional)

| Origen | Método y ruta | Destino | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `<repo>` | `POST /v1/...` | `<repo>` | <efecto> | <estado + paths/símbolos de ambos lados> |

### RabbitMQ (condicional)

| Productor | Exchange / routing key | Queue / consumidor | Efecto inmediato | Evidencia |
|---|---|---|---|---|
| `<repo>` | `<exchange>` / `<routing-key>` | `<queue>` / `<repo>` | <efecto> | <estado + paths/símbolos/binding> |

### Frontend o navegación (condicional)

| Origen | Evento/ruta | Destino | Efecto | Evidencia |
|---|---|---|---|---|
| `<repo>` | `<CustomEvent o ruta>` | `<repo>` | <efecto> | <estado + emisor/receptor> |

## Persistencia y estados (condicional)

| Repositorio | Store/colección | Escritura o lectura | Transición relevante | Evidencia |
|---|---|---|---|---|
| `<repo>` | `<colección>` | <operación> | `<estado A> → <estado B>` | <path/símbolo> |

## Happy path

1. <Paso verificable desde el trigger.>
2. <Paso verificable entre componentes.>
3. <Resultado observable.>

## Flujos alternativos y errores

### <Condición o error>

- **Se origina en**: `<repo>` — `<path>:<símbolo o línea>`
- **Propagación**: <respuesta, evento, retry, DLQ o estado>
- **Resultado observable**: <qué ve el usuario o qué estado queda>
- **Evidencia**: `Confirmado | Inferencia | Faltante | Contradicho` — <base breve>

## Efectos observables

| Efecto | Componente responsable | Cómo se verifica | Estado de evidencia |
|---|---|---|---|
| <resultado> | `<repo>` | <respuesta, estado, evento o UI> | <estado> |

## Gaps y preguntas abiertas

- [ ] <evidencia faltante y dónde buscarla, o `Ninguno`>

## Fuentes verificadas

| Repositorio/configuración | Ref/SHA o ambiente | Evidencia consultada | Qué demuestra |
|---|---|---|---|
| `<repo>` | `<ref>` / `<sha>` | `<path>:<símbolo o línea>` | <contrato o efecto> |

## Notas manuales (condicional)

<Contexto humano que debe sobrevivir a futuras actualizaciones mientras no contradiga evidencia.>
````

## Status rules

- `verified`: every edge required to reach the stated business outcome is confirmed on both sides;
  optional branches may remain listed as gaps.
- `draft`: the main outcome is supported, but one or more non-critical branches remain inferred or
  missing.
- `stale`: current evidence contradicts or postdates a material documented edge and the complete
  correction cannot yet be made.
- `blocked`: the entry, a critical boundary, or the observable outcome cannot be established.

## Diagram rules

- Prefer `flowchart TD` for branching flows and `sequenceDiagram` for predominantly linear calls.
- Keep labels short and use real Mermaid line breaks `\n`; never use `/n`, HTML, or escaped `\\n`.
- Split into summary and detailed diagrams when a single diagram would exceed 12 nodes.
- A diagram visualizes evidence already documented in the tables. It never creates evidence.
- Label inferred, missing, or contradicted edges explicitly; do not style them as confirmed.

## Update rules

1. Read the current canonical document before exploring source.
2. Preserve confirmed context and `Notas manuales` that remain compatible with current evidence.
3. Replace contradicted refs, contracts, phases, diagrams, and status in the same update.
4. Keep unresolved historical statements only when they are labelled as gaps; do not leave two
   active versions of the same edge.
5. If no material contract, phase, status, or evidence changed, leave the file byte-for-byte
   unchanged and report `no-op`.

## Security and evidence rules

- Use repository-relative paths. Never persist personal absolute paths.
- Preserve case-relevant confirmed QA/Stage test data when material to the documented flow; do not
  classify or censor it from field shape alone.
- By default, omit unrelated raw tokens, API keys, passwords, cookies, authorization headers,
  private keys, connection strings, real customer/Prod data, full unrelated payloads, and raw tool
  output. An explicit user request may include an exact value in this exact local artifact after one
  warning; it does not authorize commit, push, or publication.
- Record configuration variable names and destinations by default.
- Verify every material HTTP, messaging, persistence, or frontend edge from both sides when both
  sides exist. A document, URL, dependency, repository name, or one-sided configuration hit is a
  discovery lead, not proof.
- Source evidence does not prove deployment or runtime behavior. Keep those claims out unless the
  user supplied separately verified runtime evidence and its identity/environment is recorded.
