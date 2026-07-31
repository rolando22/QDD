from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "scripts" / "build_flow_html.py"
FIXTURE = Path(__file__).parent / "fixtures" / "flow.json"


def load_module():
    spec = importlib.util.spec_from_file_location("build_flow_html", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class BuildFlowHtmlTests(unittest.TestCase):
    def test_fixture_is_valid_and_renders_offline_html(self) -> None:
        module = load_module()
        data = module.load_flow(FIXTURE)
        rendered = module.render_html(data)

        self.assertIn("Publicar orden", rendered)
        self.assertIn("EXISTING", rendered)
        self.assertIn("publisher/src/order.publisher.ts", rendered)
        self.assertNotIn("fetch(", rendered)
        self.assertNotIn("https://", rendered)

    def test_existing_flow_requires_evidence(self) -> None:
        module = load_module()
        data = module.load_flow(FIXTURE)
        data["flows"][0].pop("evidence")

        with self.assertRaisesRegex(ValueError, "EXISTING requires evidence"):
            module.validate_flow(data)

    def test_unknown_component_is_rejected(self) -> None:
        module = load_module()
        data = module.load_flow(FIXTURE)
        data["flows"][0]["steps"][0]["to"] = "missing"

        with self.assertRaisesRegex(ValueError, "Unknown component in step to"):
            module.validate_flow(data)

    def test_cli_output_can_be_written_to_selected_directory(self) -> None:
        module = load_module()
        data = module.load_flow(FIXTURE)
        with tempfile.TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory) / "index.html"
            output.write_text(module.render_html(data), encoding="utf-8")
            self.assertTrue(output.is_file())
            self.assertIn("<main>", output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
