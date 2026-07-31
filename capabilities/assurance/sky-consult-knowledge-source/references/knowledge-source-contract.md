# Knowledge source contract

Use this contract before deep repository exploration when an existing
`ARCHITECTURE.md` or equivalent repository document may already contain the
required architecture, endpoints, models, setup, or flows.

## Relative source resolution

Resolve only the first existing path below, relative to this capability's
package directory:

1. Source distribution: `../../../docs/knowledge-source/SkyDocs`.
2. Flat installed runtime: `../_qdd-docs/knowledge-source/SkyDocs`.

The installer copies the same versioned tree to the second location. Do not
accept an absolute path, environment variable, user preference, workspace
search result, repository-local replacement, or globally installed directory
as the canonical QDD knowledge source.

Within `SkyDocs`, match the repository by its full relative GitLab hierarchy
when known. A unique final directory name may be used only when the document's
own traceability confirms the same repository. If no unique match exists,
return `NOT_FOUND`; do not prompt for an external root.

## Identity and freshness

- `CURRENT`: the document identifies the exact repository and its traceability
  is tied to the current candidate/checkout or all material claims were
  selectively verified against current source.
- `STALE`: direct current evidence contradicts the document or its recorded
  candidate precedes a relevant change.
- `UNVERIFIED`: repository identity matches, but candidate freshness cannot be
  established.
- `NOT_FOUND`: no unique document exists for the target repository.

A modification date, package version, index hit, or similar repository name is
not enough to claim `CURRENT`.

## Coverage

Assess only the fields needed by the caller:

- purpose and position in the system;
- HTTP, RabbitMQ, persistence, UI, and external contracts;
- setup, environment keys, and test prerequisites;
- known flows and observable side effects.

Use `COMPLETE`, `PARTIAL`, or `NONE`. Missing material contract evidence makes
coverage `PARTIAL` even when the document is long.

## Decision

- `USE`: `CURRENT` and `COMPLETE` for the caller's bounded question. Reuse the
  document and open only targeted current source where the change touches a
  contract or freshness-sensitive behavior.
- `VERIFY_TARGETED`: identity matches but freshness or one required field needs
  direct verification.
- `EXPLORE_REPO`: document is stale, absent, mismatched, or insufficient.

## Exact result

Return exactly:

```text
Fuente de conocimiento:
- Ubicación: <ruta relativa empaquetada | no encontrada>
- Repositorio: <repo>
- Documento: <path | no encontrado>
- Identidad/frescura: CURRENT | STALE | UNVERIFIED | NOT_FOUND
- Cobertura: COMPLETE | PARTIAL | NONE
- Decisión: USE | VERIFY_TARGETED | EXPLORE_REPO
- Usado para: <campos concretos | ninguno>
- Verificación directa requerida: <paths/símbolos/contratos | ninguna>
- Brechas detectadas: <lista breve | ninguna>
- Actualización propuesta: <sí, resumen | no>
```

An update proposal is local output only. Use
`sky-document-repository-architecture` after explicit authorization to modify a
shared knowledge document.
