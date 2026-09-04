#!/usr/bin/env python3
"""Deterministic retrieval contracts for the indexed QDD memory."""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MEMORY_DIR = ROOT / "docs" / "memory"
MEMORY = MEMORY_DIR / "qdd-sky.md"
INDEX = MEMORY_DIR / "qdd-sky.index.json"
SCRIPT = (
    ROOT
    / "capabilities"
    / "assurance"
    / "sky-retrieve-memory"
    / "scripts"
    / "retrieve_memory.py"
)


class MemoryRetrievalTests(unittest.TestCase):
    def run_retrieval(
        self,
        query: str,
        workflow: str = "sky-investigate-issue",
        workspace: str | None = None,
    ) -> tuple[str, dict]:
        command = [
            "python3",
            str(SCRIPT),
            "--memory-dir",
            str(MEMORY_DIR),
            "--workflow",
            workflow,
            "--query",
            query,
            "--metrics",
        ]
        if workspace:
            command.extend(("--workspace", workspace))
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        metrics = json.loads(result.stderr.strip().splitlines()[-1])
        return result.stdout.strip(), metrics

    def test_every_active_heading_is_indexed_exactly_once(self) -> None:
        headings = re.findall(r"^### (.+)$", MEMORY.read_text(encoding="utf-8"), re.MULTILINE)
        entries = json.loads(INDEX.read_text(encoding="utf-8"))["entries"]
        indexed_headings = [entry["heading"] for entry in entries]
        identifiers = [entry["id"] for entry in entries]

        self.assertEqual(sorted(headings), sorted(indexed_headings))
        self.assertEqual(len(indexed_headings), len(set(indexed_headings)))
        self.assertEqual(len(identifiers), len(set(identifiers)))

    def test_focal_queries_recall_expected_entries_without_noise(self) -> None:
        scenarios = [
            ("flag cron no detiene procesamiento", "sky-investigate-issue", {"scheduled-processing-sla", "feature-flag-boundary"}),
            ("pantalla vacia error 500 request pendiente", "sky-investigate-issue", {"explicit-ui-states"}),
            ("cache key filtro ttl", "sky-take-ticket", {"complete-cache-contract"}),
            ("deprecar repositorio vacio imagen desplegada", "sky-investigate-issue", {"runtime-use-before-deprecation"}),
            ("porcentaje muestra denominador logs", "sky-investigate-issue", {"correlate-before-aggregating"}),
            ("mock commonjs serializacion", "sky-verify-change", {"runtime-faithful-mocks"}),
            ("race condition estado terminal transaccion", "sky-take-ticket", {"terminal-state-concurrency"}),
            ("url tracking query params identidad", "sky-take-ticket", {"stable-business-identity"}),
            ("documento estado final alternativas descartadas", "sky-prepare-release", {"final-state-documents"}),
            ("costo tokens benchmark varianza", "sky-verify-change", {"repeated-measurement"}),
            ("sin acceso evidencia faltante permiso", "sky-investigate-issue", {"unavailable-evidence-gap"}),
            ("reintento idempotencia backoff estado fallido", "sky-investigate-issue", {"async-failure-recovery"}),
            ("itinerario ida vuelta ultimo segmento", "sky-take-ticket", {"collection-business-meaning"}),
            ("fuente de verdad valor compartido recalcular", "sky-take-ticket", {"shared-business-authority"}),
            ("zona horaria utc horario de verano", "sky-take-ticket", {"time-boundary-semantics"}),
            ("clasificar errores transporte proveedor parsing", "sky-investigate-issue", {"classify-outcomes"}),
            ("codigo proveedor correlador error normalizado", "sky-investigate-issue", {"classify-outcomes"}),
            ("health logs silenciosos cola pendiente", "sky-investigate-issue", {"prove-boundary-progress"}),
            ("configuracion declarativa binding existente despliegue", "sky-prepare-release", {"external-state-reconciliation"}),
        ]
        recalled: set[str] = set()
        for query, workflow, expected in scenarios:
            with self.subTest(query=query):
                output, metrics = self.run_retrieval(query, workflow)
                self.assertEqual(set(metrics["matches"]), expected)
                recalled.update(metrics["matches"])
                self.assertNotIn("# QDD Sky memory", output)
                self.assertLessEqual(len(metrics["matches"]), 3)
                self.assertLessEqual(metrics["output_words"], 300)
                self.assertGreater(metrics["context_reduction_percent"], 75)
        indexed = {
            entry["id"]
            for entry in json.loads(INDEX.read_text(encoding="utf-8"))["entries"]
        }
        self.assertEqual(recalled, indexed)

    def test_irrelevant_query_returns_no_context(self) -> None:
        output, metrics = self.run_retrieval("receta de cocina fotografia")
        self.assertEqual(output, "NO_RELEVANT_QDD_MEMORY")
        self.assertEqual(metrics["matches"], [])
        self.assertEqual(metrics["output_words"], 0)

    def test_workspace_sync_replaces_only_managed_files(self) -> None:
        with tempfile.TemporaryDirectory() as workspace:
            memory_dir = Path(workspace) / ".sky-ai" / "memory"
            memory_dir.mkdir(parents=True)
            personal = memory_dir / "personal.md"
            personal.write_bytes(b"private personal memory\n")
            (memory_dir / "qdd-sky.md").write_text("stale\n", encoding="utf-8")
            (memory_dir / "qdd-sky.index.json").write_text("{}\n", encoding="utf-8")

            _, metrics = self.run_retrieval("cache key filtro", workspace=workspace)

            self.assertEqual(personal.read_bytes(), b"private personal memory\n")
            self.assertEqual((memory_dir / "qdd-sky.md").read_bytes(), MEMORY.read_bytes())
            self.assertEqual((memory_dir / "qdd-sky.index.json").read_bytes(), INDEX.read_bytes())
            self.assertEqual(set(metrics["synced"]), {"qdd-sky.md", "qdd-sky.index.json"})

            _, second_metrics = self.run_retrieval("cache key filtro", workspace=workspace)
            self.assertEqual(second_metrics["synced"], [])


if __name__ == "__main__":
    unittest.main()
