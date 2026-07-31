#!/usr/bin/env python3
from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path


CERTAINTY_STATES = {"EXISTING", "INFERRED", "PROPOSED"}
IDENTIFIER = re.compile(r"^[A-Za-z0-9_-]+$")


def escape(value: object) -> str:
    return html.escape(str(value), quote=True)


def load_flow(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    validate_flow(data)
    return data


def validate_flow(data: dict) -> None:
    for field in ("title", "components", "flows"):
        if not data.get(field):
            raise ValueError(f"Missing root field: {field}")

    component_ids: set[str] = set()
    for index, component in enumerate(data["components"]):
        for field in ("id", "label", "type"):
            if not component.get(field):
                raise ValueError(f"components[{index}] missing field: {field}")
        component_id = str(component["id"])
        if not IDENTIFIER.fullmatch(component_id):
            raise ValueError(f"Invalid component id: {component_id}")
        if component_id in component_ids:
            raise ValueError(f"Duplicated component id: {component_id}")
        component_ids.add(component_id)

    flow_ids: set[str] = set()
    for flow_index, flow in enumerate(data["flows"]):
        for field in (
            "id",
            "label",
            "status",
            "summary",
            "expectedBusinessResult",
            "risk",
            "steps",
        ):
            if not flow.get(field):
                raise ValueError(f"flows[{flow_index}] missing field: {field}")
        flow_id = str(flow["id"])
        if not IDENTIFIER.fullmatch(flow_id):
            raise ValueError(f"Invalid flow id: {flow_id}")
        if flow_id in flow_ids:
            raise ValueError(f"Duplicated flow id: {flow_id}")
        flow_ids.add(flow_id)
        status = str(flow["status"]).upper()
        if status not in CERTAINTY_STATES:
            raise ValueError(
                f"flows[{flow_index}] invalid status: {status}; expected {sorted(CERTAINTY_STATES)}"
            )
        if status == "EXISTING" and not flow.get("evidence"):
            raise ValueError(f"flows[{flow_index}] EXISTING requires evidence")
        for step_index, step in enumerate(flow["steps"]):
            for field in ("from", "to", "label"):
                if not step.get(field):
                    raise ValueError(
                        f"flows[{flow_index}].steps[{step_index}] missing field: {field}"
                    )
            if step["from"] not in component_ids:
                raise ValueError(f"Unknown component in step from: {step['from']}")
            if step["to"] not in component_ids:
                raise ValueError(f"Unknown component in step to: {step['to']}")


def render_flow(flow: dict, hidden: bool) -> str:
    steps = "".join(
        f"""<li><strong>{escape(step['label'])}</strong>
        <span>{escape(step['from'])} → {escape(step['to'])}</span>
        <small>{escape(step.get('payload', ''))}</small></li>"""
        for step in flow["steps"]
    )
    return f"""<article class="flow" id="flow-{escape(flow['id'])}" {'hidden' if hidden else ''}>
      <p class="certainty {escape(flow['status']).lower()}">{escape(flow['status'])}</p>
      <h2>{escape(flow['label'])}</h2>
      <p>{escape(flow['summary'])}</p>
      <dl>
        <div><dt>Resultado esperado</dt><dd>{escape(flow['expectedBusinessResult'])}</dd></div>
        <div><dt>Riesgo / gap</dt><dd>{escape(flow['risk'])}</dd></div>
        <div><dt>Evidencia</dt><dd>{escape(flow.get('evidence', 'Pendiente'))}</dd></div>
      </dl>
      <h3>Pasos</h3><ol>{steps}</ol>
    </article>"""


def render_html(data: dict) -> str:
    validate_flow(data)
    buttons = "".join(
        f'<button type="button" data-flow="{escape(flow["id"])}">{escape(flow["label"])}</button>'
        for flow in data["flows"]
    )
    flows = "".join(render_flow(flow, index > 0) for index, flow in enumerate(data["flows"]))
    components = "".join(
        f"""<li><strong>{escape(component['label'])}</strong>
        <span>{escape(component['type'])}</span><small>{escape(component.get('description', ''))}</small></li>"""
        for component in data["components"]
    )
    context = data.get("context") or {}
    context_html = "".join(
        f"<p><strong>{escape(key)}:</strong> {escape(value)}</p>" for key, value in context.items()
    )
    return f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape(data['title'])}</title>
  <style>
    :root {{ --bg:#f4f1ea; --surface:#fffdf8; --text:#202523; --muted:#5f6864; --border:#c9cec8; --accent:#a94f2a; --ok:#236c4d; --warn:#8a5b00; font-family: ui-sans-serif,system-ui,sans-serif; }}
    * {{ box-sizing:border-box; }} body {{ margin:0; background:var(--bg); color:var(--text); line-height:1.5; }}
    header,main,footer {{ width:min(76rem,calc(100% - 2rem)); margin-inline:auto; }} header {{ padding:1.5rem 0 1rem; }}
    h1 {{ margin:0; font-size:clamp(1.8rem,5vw,3.5rem); line-height:1.05; }} .subtitle {{ color:var(--muted); max-width:70ch; }}
    nav {{ display:flex; flex-wrap:wrap; gap:.5rem; margin:1rem 0; }} button {{ border:1px solid var(--border); border-radius:.5rem; background:var(--surface); color:var(--text); padding:.65rem .8rem; font:inherit; cursor:pointer; }}
    button[aria-pressed="true"] {{ border-color:var(--accent); box-shadow:0 0 0 2px color-mix(in srgb,var(--accent) 25%,transparent); }}
    .layout {{ display:grid; grid-template-columns:minmax(0,2fr) minmax(16rem,1fr); gap:1rem; }}
    .flow,.side {{ min-width:0; padding:clamp(1rem,3vw,1.5rem); border:1px solid var(--border); border-radius:.8rem; background:var(--surface); }}
    .certainty {{ display:inline-block; margin:0; border:1px solid currentColor; border-radius:999px; padding:.2rem .55rem; font-weight:800; font-size:.75rem; }}
    .existing {{ color:var(--ok); }} .inferred {{ color:var(--warn); }} .proposed {{ color:var(--accent); }}
    dl {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,14rem),1fr)); gap:.75rem; }} dl div,ol li,.components li {{ min-width:0; padding:.8rem; border:1px solid var(--border); border-radius:.55rem; }}
    dt {{ font-weight:800; }} dd {{ margin:.3rem 0 0; color:var(--muted); }} ol,.components {{ display:grid; gap:.6rem; padding-left:0; list-style-position:inside; }}
    li span,li small {{ display:block; overflow-wrap:anywhere; }} li span {{ color:var(--accent); }} li small {{ color:var(--muted); }}
    :focus-visible {{ outline:3px solid var(--accent); outline-offset:3px; }} footer {{ padding:1.5rem 0; color:var(--muted); }}
    @media (max-width:760px) {{ .layout {{ grid-template-columns:1fr; }} }}
    @media (prefers-reduced-motion:reduce) {{ *,*::before,*::after {{ scroll-behavior:auto!important; transition:none!important; }} }}
  </style>
</head>
<body>
  <header><h1>{escape(data['title'])}</h1><p class="subtitle">{escape(data.get('subtitle', 'Flujos, evidencia, riesgos y resultados esperados.'))}</p></header>
  <main>
    <nav aria-label="Seleccionar flujo">{buttons}</nav>
    <div class="layout"><section aria-label="Detalle del flujo">{flows}</section>
      <aside class="side"><h2>Componentes</h2><ul class="components">{components}</ul>{context_html}</aside></div>
  </main>
  <footer>Artefacto local generado desde un modelo de flujo validado.</footer>
  <script>
    const buttons = [...document.querySelectorAll('[data-flow]')];
    const flows = [...document.querySelectorAll('.flow')];
    function showFlow(id) {{
      buttons.forEach((button) => button.setAttribute('aria-pressed', String(button.dataset.flow === id)));
      flows.forEach((flow) => {{ flow.hidden = flow.id !== `flow-${{id}}`; }});
    }}
    buttons.forEach((button) => button.addEventListener('click', () => showFlow(button.dataset.flow)));
    showFlow(buttons[0].dataset.flow);
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Build standalone HTML from a validated flow JSON.")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        data = load_flow(args.source)
        rendered = render_html(data)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        parser.error(str(error))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(rendered, encoding="utf-8")
    print(args.output.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
