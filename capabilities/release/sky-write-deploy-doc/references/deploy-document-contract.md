# Deploy document contract

Use this document only for an explicitly requested or genuinely complex
release handoff. The Jira Step remains the routine repository/tag inventory.

## Required structure

Keep these headings and order:

```markdown
# Issues Relacionados

## Épica: [VC-691](<jira-browse-base>/VC-691) <resumen>

### Tareas de la épica:
- [VC-692](<jira-browse-base>/VC-692) <resumen> — **<status>**
- [VC-693](<jira-browse-base>/VC-693) <resumen> — **<status>**

## Tareas adicionales
- [VC-893](<jira-browse-base>/VC-893) <resumen> — **Bug** (**<status>**)

## Paso Regular QA
- [QA-1162](<jira-browse-base>/QA-1162) <summary>

---

# Microservicios Involucrados

| **Componente** | **Tipo** | **Tag** | **Ticket** |
| --- | --- | --- | --- |
| `repo-name` | Backend (microservicio) | vX.Y.Z | VC-123 |
```

`Issues Relacionados` and `Microservicios Involucrados` are required. Omit an
empty epic, additional-tasks, or QA-Step subsection; never leave placeholders.
The component table must contain every confirmed deployable repository.

Use the organizational Jira browse base from the shared delivery standard and
verify it against current Atlassian metadata. Resolve all repository/tag facts
from current evidence. Do not embed personal paths or identity values.

## Conditional sections

Add `Orden de Deploy` only when a confirmed dependency requires it:

```markdown
---

# Orden de Deploy

1. `repo-backend vX.Y.Z  ← backend antes que consumidores`
2. `repo-frontend-a vA.B.C  ┐`
3. `repo-frontend-b vD.E.F  ┘ pueden ser paralelos entre sí`

**Razón:** <evidencia de la dependencia>
```

Add the RabbitMQ section only when queues, exchanges, bindings, routing keys,
DLX, or DLQ are created, changed, or removed:

```markdown
---

# Colas RabbitMQ Afectadas

| **Cola / Exchange** | **Acción** | **Ambiente** | **Detalle** |
| --- | --- | --- | --- |
| `booking.fulfillment.queue` | Crear | QA, STAGE, PROD | <detalle confirmado> |

**Notas:** <prerrequisito confirmado>
```

Omit any optional section without direct evidence. Never invent deploy order,
owners, queue names, test results, or runtime success. Configuration,
database/migration, feature-flag, rollback, QA execution, and evidence details
remain in their owning operational artifacts; do not add sections to this
exact deploy document format.

## Final handoff

Return exactly:

```text
Deploy document:
- Path: <workspace-relative path>
- Title: <deploy title>
- Components: <count>
- Optional sections: <section names | none>
- Unresolved inputs: <none | exact inputs>
- Publication: NOT_REQUESTED | PENDING_APPROVAL

Next recommended capability: `sky-publish-confluence-document` | <none>
```

Recommend publication only when the user requested Confluence publication or
the final content/destination still needs explicit approval. Jira linking is a
separate approved `sky-link-release-doc-in-jira` mutation after publication.
