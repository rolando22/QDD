from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


TEMPLATE = Path(__file__).parents[1] / "assets" / "explainer-template.html"
QUALITY = Path(__file__).parents[1] / "references" / "html-quality.md"


class ExplainerTemplateTests(unittest.TestCase):
    def test_template_is_local_and_has_accessibility_landmarks(self) -> None:
        content = TEMPLATE.read_text(encoding="utf-8")

        self.assertIn('<html lang="es">', content)
        self.assertIn("<main", content)
        self.assertEqual(content.count("<h1>"), 1)
        self.assertNotRegex(content, re.compile(r"(?:src|href)=[\"']https?://"))
        self.assertIn("prefers-reduced-motion", content)

    def test_quality_contract_keeps_deterministic_diagram_rules(self) -> None:
        content = QUALITY.read_text(encoding="utf-8")

        for marker in (
            "theme: 'base'",
            "flowchart TD",
            "18–20 px",
            "Ctrl/Cmd-scroll",
            "page-level `.node`",
            "stateDiagram-v2",
        ):
            self.assertIn(marker, content)


SCRIPT = Path(__file__).parents[1] / 'scripts' / 'check_html_layout.mjs'


class LayoutPreflightTests(unittest.TestCase):
    def run_preflight(self, explicit: bool):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copy2(SCRIPT, root / 'checker.mjs')
            package = root / 'node_modules' / 'playwright'
            package.mkdir(parents=True)
            (package / 'package.json').write_text(
                '{"type":"module","exports":"./index.js"}'
            )
            (package / 'index.js').write_text(
                'export const chromium = {'
                'executablePath: () => process.env.TEST_BROWSER_PATH,'
                'launch: () => { throw new Error("Unexpected browser launch"); }'
                '};'
            )
            environment = os.environ.copy()
            environment.pop('PLAYWRIGHT_EXECUTABLE_PATH', None)
            environment['TEST_BROWSER_PATH'] = str(root / 'missing-browser')
            if explicit:
                executable = root / 'existing-browser'
                executable.write_text('not a real browser: preflight must not execute it')
                executable.chmod(0o700)
                environment['PLAYWRIGHT_EXECUTABLE_PATH'] = str(executable)
            result = subprocess.run(
                ['node', str(root / 'checker.mjs'), '--preflight'],
                capture_output=True, text=True, env=environment, check=False,
            )
            self.assertEqual(result.stderr, '')
            self.assertFalse((root / 'layout-report.json').exists())
            return result.returncode, json.loads(result.stdout)

    def test_missing_browser_is_blocked_without_launch_or_install(self):
        code, report = self.run_preflight(False)
        self.assertEqual(code, 2)
        self.assertEqual(report['status'], 'BLOCKED')
        self.assertEqual(report['launchCheck'], 'NOT_RUN')

    def test_explicit_existing_binary_is_not_reported_as_a_launch_pass(self):
        code, report = self.run_preflight(True)
        self.assertEqual(code, 0)
        self.assertEqual(report['status'], 'AVAILABLE')
        self.assertTrue(report['executablePath'].endswith('existing-browser'))
        self.assertEqual(report['launchCheck'], 'NOT_RUN')


if __name__ == "__main__":
    unittest.main()
