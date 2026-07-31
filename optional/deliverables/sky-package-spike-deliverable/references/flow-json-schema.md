# Flow JSON schema

Use this format with `scripts/build_flow_html.py`:

```json
{
  "title": "Nombre del flujo",
  "subtitle": "Una frase opcional de contexto.",
  "context": {
    "finding": "Hallazgo o decisión transversal",
    "evidence": "Fuente concreta"
  },
  "components": [
    {
      "id": "publisher",
      "label": "publisher-service",
      "type": "backend",
      "description": "Rol del componente."
    }
  ],
  "flows": [
    {
      "id": "publish-order",
      "label": "Publicar orden",
      "status": "EXISTING",
      "evidence": "repository/path/file.ts",
      "summary": "Qué pasa y cuándo.",
      "expectedBusinessResult": "Resultado observable esperado.",
      "risk": "Riesgo o gap principal.",
      "steps": [
        {
          "from": "publisher",
          "to": "consumer",
          "label": "Publica evento",
          "payload": "orderId + status"
        }
      ]
    }
  ]
}
```

## Required fields

| Field | Required | Rule |
|---|---|---|
| `title` | yes | Visible artifact title. |
| `components[].id` | yes | Unique stable identifier without spaces. |
| `components[].label` | yes | Real visible component name. |
| `components[].type` | yes | `frontend`, `backend`, `data`, `external`, or `user`; unknown values render as backend. |
| `flows[].id` | yes | Unique stable flow identifier. |
| `flows[].label` | yes | Concise visible flow name. |
| `flows[].status` | yes | `EXISTING`, `INFERRED`, or `PROPOSED`. |
| `flows[].evidence` | conditional | Required for `EXISTING`; exact source or observable proof. |
| `flows[].summary` | yes | Concise behavior or proposal. |
| `flows[].expectedBusinessResult` | yes | Observable result. |
| `flows[].risk` | yes | Risk, gap, or limitation. |
| `flows[].steps[]` | yes | Ordered edges between declared components. |

Do not use `EXISTING` for an inference or future proposal. Unknown evidence remains explicit.
