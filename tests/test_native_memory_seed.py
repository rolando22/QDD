#!/usr/bin/env python3
"""Deterministic seed manifest and provider-plan contracts."""

from __future__ import annotations

import importlib.util
import json
import sys
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (
    ROOT
    / "capabilities"
    / "assurance"
    / "sky-seed-native-memory"
    / "scripts"
    / "seed_memory.py"
)
MEMORY_DIR = ROOT / "docs" / "memory"

spec = importlib.util.spec_from_file_location("seed_memory", SCRIPT)
seed_memory = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(seed_memory)


class NativeMemorySeedTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest, self.sections = seed_memory.load_seed(MEMORY_DIR)
        seed_memory.validate(self.manifest, self.sections)
        self.active = [
            entry for entry in self.manifest["entries"] if entry["status"] == "active"
        ]

    def record(self, entry: dict, project: str = "sky-airline") -> dict:
        record = seed_memory.desired_record(self.manifest, self.sections, entry)
        return {
            "project": project,
            "scope": record["scope"],
            "topic_key": record["topic_key"],
            "content": record["content"],
        }

    def states(self, existing: list[dict], project: str = "sky-airline") -> dict[str, str]:
        return {
            item["id"]: item["state"]
            for item in seed_memory.build_plan(
                self.manifest,
                self.sections,
                seed_memory.extract_existing(existing),
                project,
            )
        }

    def test_manifest_is_valid_and_renders_only_active_records(self) -> None:
        self.assertEqual(len(self.manifest["entries"]), 19)
        self.assertEqual(len(self.active), 18)
        for entry in self.active:
            record = seed_memory.desired_record(self.manifest, self.sections, entry)
            self.assertEqual(record["topic_key"], f"qdd-sky/{entry['id']}")
            self.assertEqual(record["scope"], "project")
            self.assertIn(f"QDD-SEED-CHECKSUM: {entry['checksum']}", record["content"])

    def test_first_plan_adds_active_records_and_never_seeds_retired_id(self) -> None:
        states = self.states([])
        self.assertEqual(sum(state == "ADD" for state in states.values()), 18)
        self.assertEqual(states["unavailable-evidence-gap"], "RETIRED_NOT_PRESENT")

    def test_second_plan_is_idempotent(self) -> None:
        existing = [self.record(entry) for entry in self.active]
        states = self.states(existing)
        self.assertEqual(sum(state == "UNCHANGED" for state in states.values()), 18)
        self.assertNotIn("ADD", states.values())
        self.assertNotIn("UPDATE", states.values())

    def test_only_one_intact_older_learning_is_updated(self) -> None:
        existing = [self.record(entry) for entry in self.active]
        target = existing[0]
        markers, payload = seed_memory.parse_managed_content(target["content"])
        older_payload = payload.replace("Trace its exact key", "Trace the exact key", 1)
        older_checksum = seed_memory.checksum(older_payload)
        target["content"] = target["content"].replace(markers["checksum"], older_checksum, 1)
        target["content"] = target["content"].replace(payload, older_payload, 1)
        self.manifest["seed_version"] += 1

        states = self.states(existing)
        self.assertEqual(states[self.active[0]["id"]], "UPDATE")
        self.assertEqual(sum(state == "UNCHANGED" for state in states.values()), 17)

    def test_changed_content_requires_a_strictly_newer_incoming_version(self) -> None:
        record = self.record(self.active[0])
        markers, payload = seed_memory.parse_managed_content(record["content"])
        changed = payload + "Different managed learning\n"
        content = record["content"].replace(payload, changed).replace(
            markers["checksum"], seed_memory.checksum(changed))
        for version in (str(self.manifest["seed_version"]),
                        str(self.manifest["seed_version"] + 1), "invalid", ""):
            with self.subTest(stored_version=version):
                record["content"] = content.replace(
                    f"QDD-SEED-VERSION: {markers['version']}\n",
                    f"QDD-SEED-VERSION: {version}\n" if version else "")
                self.assertEqual(self.states([record])[self.active[0]["id"]], "CONFLICT")

    def test_engram_prewrite_rejects_stale_observations_even_if_state_matches(self) -> None:
        entry_id = self.active[0]["id"]
        record = self.record(self.active[0])
        markers, payload = seed_memory.parse_managed_content(record["content"])
        old = payload + "Older learning\n"
        record["content"] = record["content"].replace(payload, old).replace(
            markers["checksum"], seed_memory.checksum(old))
        self.manifest["seed_version"] += 1
        approved = seed_memory.build_plan(self.manifest, self.sections, [record], "sky-airline")
        result = seed_memory.verify_engram_write(self.manifest, self.sections, [record],
                                                "sky-airline", approved, entry_id)
        self.assertEqual(result["content"], self.record(self.active[0])["content"])
        changed = old + "Concurrent intact managed update\n"
        record["content"] = record["content"].replace(old, changed).replace(
            seed_memory.checksum(old), seed_memory.checksum(changed))
        self.assertEqual(self.states([record])[entry_id], "UPDATE")
        with self.assertRaises(seed_memory.SeedError):
            seed_memory.verify_engram_write(self.manifest, self.sections, [record],
                                            "sky-airline", approved, entry_id)

    def test_engram_prewrite_binds_absence_project_seed_and_observation_identity(self) -> None:
        entry_id = self.active[0]["id"]
        approved = seed_memory.build_plan(self.manifest, self.sections, [], "sky-airline")
        seed_memory.verify_engram_write(self.manifest, self.sections, [],
                                        "sky-airline", approved, entry_id)
        for records, project, manifest in (
            ([self.record(self.active[0])], "sky-airline", self.manifest),
            ([], "other-project", self.manifest),
            ([], "sky-airline", {**self.manifest, "seed_version": 2}),
        ):
            with self.subTest(project=project, version=manifest["seed_version"], records=bool(records)):
                with self.assertRaises(seed_memory.SeedError):
                    seed_memory.verify_engram_write(manifest, self.sections, records,
                                                    project, approved, entry_id)
        record = self.record(self.active[0])
        record["observation_header"] = "#42 [learning] Original title"
        self.manifest["seed_version"] += 1
        self.sections[self.active[0]["heading"]] += "New seed content\n"
        self.active[0]["checksum"] = seed_memory.checksum(self.sections[self.active[0]["heading"]])
        approved = seed_memory.build_plan(self.manifest, self.sections, [record], "sky-airline")
        record["observation_header"] = "#43 [learning] Replacement observation"
        with self.assertRaises(seed_memory.SeedError):
            seed_memory.verify_engram_write(self.manifest, self.sections, [record],
                                            "sky-airline", approved, entry_id)

    def test_engram_cli_verifies_fresh_state_before_emitting_write_payload(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            existing = root / "observations.json"
            existing.write_text("[]")
            approved = root / "approved.json"
            approved.write_text(json.dumps(seed_memory.build_plan(
                self.manifest, self.sections, [], "sky-airline")))
            args = [sys.executable, str(SCRIPT), "--memory-dir", str(MEMORY_DIR),
                    "verify-engram", "--existing-file", str(existing),
                    "--approved-plan", str(approved), "--project", "sky-airline",
                    "--id", self.active[0]["id"]]
            result = subprocess.run(args, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["content"], self.record(self.active[0])["content"])
            existing.write_text(json.dumps([self.record(self.active[0])]))
            result = subprocess.run(args, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertIn("CONFLICT", result.stderr)

    def test_user_modified_qdd_record_is_a_conflict(self) -> None:
        existing = [self.record(self.active[0])]
        existing[0]["content"] += "user edit\n"
        states = self.states(existing)
        self.assertEqual(states[self.active[0]["id"]], "CONFLICT")

    def test_other_projects_scopes_and_topics_are_ignored(self) -> None:
        target = self.record(self.active[0], project="another-project")
        personal = self.record(self.active[1])
        personal["scope"] = "personal"
        unrelated = {
            "project": "sky-airline",
            "scope": "project",
            "topic_key": "personal/unrelated",
            "content": "owned by the user",
        }
        states = self.states([target, personal, unrelated])
        self.assertEqual(states[self.active[0]["id"]], "ADD")
        self.assertEqual(states[self.active[1]["id"]], "ADD")

    def test_unknown_or_malformed_provider_state_fails_closed(self) -> None:
        for raw in ({}, {"result": []}, [None, "bad"], [{"topic_key": "qdd-sky/x"}]):
            with self.subTest(raw=raw):
                with self.assertRaises(seed_memory.SeedError):
                    seed_memory.extract_existing(raw)

    def test_real_engram_text_result_normalizes_for_full_checksum_readback(self) -> None:
        record = seed_memory.desired_record(self.manifest, self.sections, self.active[0])
        result = (
            f"#42 [{record['type']}] {record['title']}\n"
            f"{record['content']}"
            "Session: manual-save\n"
            "Project: sky-airline\n"
            "Scope: project\n"
            f"Topic: {record['topic_key']}\n"
            "Created: 2026-09-10 12:00:00\n"
        )
        normalized = seed_memory.normalize_engram_result(result)
        self.assertEqual(normalized["observation_header"], result.splitlines()[0])
        states = self.states([normalized])
        self.assertEqual(states[self.active[0]["id"]], "UNCHANGED")

        normalized["content"] += "truncated or changed\n"
        states = self.states([normalized])
        self.assertEqual(states[self.active[0]["id"]], "CONFLICT")

    def test_unsupported_engram_text_shape_fails_closed(self) -> None:
        for result in ("", "{}", "#42 [learning] title\n\ncontent only"):
            with self.subTest(result=result):
                with self.assertRaises(seed_memory.SeedError):
                    seed_memory.normalize_engram_result(result)

    def test_checksum_maintenance_accepts_a_valid_changed_learning(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            memory_dir = Path(temporary)
            for name in ("qdd-sky.md", "qdd-sky.seed.json"):
                (memory_dir / name).write_bytes((MEMORY_DIR / name).read_bytes())
            source = memory_dir / "qdd-sky.md"
            source.write_text(
                source.read_text(encoding="utf-8").replace(
                    "Trace its exact key", "Trace the exact key", 1
                ),
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts/maintain_memory_seed.py"),
                 "--memory-dir", str(memory_dir)], capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            refreshed, refreshed_sections = seed_memory.load_seed(memory_dir)
            seed_memory.validate(refreshed, refreshed_sections)

    def test_contract_fails_closed_and_requires_readback(self) -> None:
        skill = (
            ROOT
            / "capabilities"
            / "assurance"
            / "sky-seed-native-memory"
            / "SKILL.md"
        ).read_text(encoding="utf-8")
        contract = (
            ROOT
            / "capabilities"
            / "assurance"
            / "sky-seed-native-memory"
            / "references"
            / "native-memory-seed-contract.md"
        ).read_text(encoding="utf-8")
        self.assertIn("NOT_ACTIVATED_UNSUPPORTED", skill)
        self.assertIn("zero writes and no fallback", skill)
        self.assertIn("Read every changed record back", skill)
        self.assertIn("Continue other independent IDs", contract)
        self.assertIn("Finish `PARTIAL`", contract)
        self.assertIn("Second execution", contract)
        self.assertIn("perform zero writes", contract)
        self.assertIn("verify-engram", skill)
        self.assertIn("--approved-plan <approved-plan-json>", contract)
        self.assertIn("Do not\nreuse observations captured before approval", contract)


if __name__ == "__main__":
    unittest.main()
