#!/usr/bin/env python3
"""Deterministic contracts for the plugin build.

The build is the only thing standing between the grouped source tree and what
users actually install, so every flattening invariant it relies on is asserted
here rather than discovered after a release.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_plugins  # noqa: E402

VERSION = "9.9.9-test"
ARGUMENT_HINT_RE = re.compile(r"^- Argument hint: `(.+)`\s*$", re.MULTILINE)


def source_skills() -> dict[str, Path]:
    packages: dict[str, Path] = {}
    for pattern in ("workflows/*", "capabilities/*/*", "optional/*/*"):
        for path in ROOT.glob(pattern):
            if (path / "SKILL.md").is_file():
                packages[path.name] = path
    return packages


def frontmatter(markdown: Path) -> dict[str, str]:
    lines, _ = build_plugins.split_frontmatter(markdown.read_text(encoding="utf-8"))
    fields = {}
    for line in lines:
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields


class PluginBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._temporary = tempfile.TemporaryDirectory()
        cls.out = Path(cls._temporary.name) / "build"
        assert build_plugins.main(["--version", VERSION, "--out", str(cls.out)]) == 0
        cls.catalog, cls.specs = build_plugins.load_catalog()
        cls.core = next(spec for spec in cls.specs if spec.is_core)
        cls.sources = source_skills()

    @classmethod
    def tearDownClass(cls) -> None:
        cls._temporary.cleanup()

    def plugin_dir(self, spec: build_plugins.PluginSpec) -> Path:
        return self.out if spec.is_core else self.out / "optional" / spec.name

    def installed(self) -> dict[str, Path]:
        packages: dict[str, Path] = {}
        for skill_md in self.out.glob("skills/*/SKILL.md"):
            packages[skill_md.parent.name] = skill_md.parent
        for skill_md in self.out.glob("optional/*/skills/*/SKILL.md"):
            name = skill_md.parent.name
            self.assertNotIn(name, packages, f"{name} is packaged by two plugins")
            packages[name] = skill_md.parent
        return packages

    # -- layout -----------------------------------------------------------

    def test_the_output_root_is_the_core_plugin(self) -> None:
        # Codex resolves its catalog from a cloned repository root and OpenCode
        # loads a package entry point from one, so the core plugin is the root.
        self.assertTrue((self.out / "skills").is_dir())
        self.assertTrue((self.out / ".claude-plugin" / "plugin.json").is_file())
        self.assertEqual(
            json.loads((self.out / ".claude-plugin" / "plugin.json").read_text())["name"],
            self.core.name,
        )

    def test_every_source_skill_is_packaged_exactly_once(self) -> None:
        self.assertEqual(set(self.installed()), set(self.sources))

    def test_skills_are_flat_and_container_directories_are_dropped(self) -> None:
        for skills_dir in [self.out / "skills", *self.out.glob("optional/*/skills")]:
            for child in skills_dir.iterdir():
                if child.name == "_qdd-docs":
                    continue
                self.assertTrue(
                    (child / "SKILL.md").is_file(),
                    f"{child} is in the flat skills root without a SKILL.md",
                )
            for container in ("workflows", "capabilities", "optional"):
                self.assertFalse((skills_dir / container).exists())

    def test_every_optional_group_is_claimed_by_a_plugin(self) -> None:
        claimed = {pattern for spec in self.specs for pattern in spec.include}
        for group in (ROOT / "optional").iterdir():
            if group.is_dir():
                self.assertIn(f"optional/{group.name}/*", claimed)

    # -- invocation hints -------------------------------------------------

    def test_materialized_hints_are_exactly_the_declared_ones(self) -> None:
        declared = {}
        for name, path in self.sources.items():
            match = ARGUMENT_HINT_RE.search((path / "SKILL.md").read_text(encoding="utf-8"))
            if match:
                declared[name] = match.group(1)
        self.assertTrue(declared, "no package declares an invocation hint")

        for name, package in self.installed().items():
            fields = frontmatter(package / "SKILL.md")
            if name in declared:
                self.assertEqual(
                    build_plugins.parse_yaml_double_quoted(fields["argument-hint"]),
                    declared[name],
                    f"{name}: materialized hint is not the declared one",
                )
            else:
                self.assertNotIn(
                    "argument-hint", fields, f"{name}: hint invented without a declaration"
                )

    def test_a_quoted_declaration_survives_the_yaml_round_trip(self) -> None:
        # `sky-triage-sabre` declares a hint whose value is itself quoted. As a
        # plain YAML scalar the quotes would be stripped and the installed hint
        # would no longer match the declaration.
        for literal in ("'<log/error/servicio/trace_id>'", 'a "b" c', "back\\slash"):
            self.assertEqual(
                build_plugins.parse_yaml_double_quoted(
                    build_plugins.yaml_double_quote(literal)
                ),
                literal,
            )

    def test_the_portable_declaration_stays_in_the_skill_body(self) -> None:
        # Runtimes that do not read `argument-hint` frontmatter still need the
        # required invocation syntax.
        for name, package in self.installed().items():
            source = (self.sources[name] / "SKILL.md").read_text(encoding="utf-8")
            if ARGUMENT_HINT_RE.search(source):
                _, body = build_plugins.split_frontmatter(
                    (package / "SKILL.md").read_text(encoding="utf-8")
                )
                self.assertIsNotNone(
                    ARGUMENT_HINT_RE.search(body), f"{name}: portable declaration was dropped"
                )

    def test_codex_metadata_is_preserved_literally(self) -> None:
        expected = {
            path.parents[1].name for path in ROOT.glob("*/*/*/agents/openai.yaml")
        } | {path.parents[1].name for path in ROOT.glob("*/*/agents/openai.yaml")}
        self.assertTrue(expected, "no package ships Codex runtime metadata")

        for name, package in self.installed().items():
            copied = package / "agents" / "openai.yaml"
            self.assertEqual(
                copied.is_file(), name in expected, f"{name}: openai.yaml presence changed"
            )
            if copied.is_file():
                self.assertEqual(
                    copied.read_text(encoding="utf-8"),
                    (self.sources[name] / "agents" / "openai.yaml").read_text(encoding="utf-8"),
                    f"{name}: openai.yaml was not preserved literally",
                )

    # -- agents -----------------------------------------------------------

    def test_packaged_agents_are_materialized_read_only(self) -> None:
        contracts = sorted(ROOT.glob("capabilities/*/*/agent/*/AGENT.md"))
        self.assertEqual(len(contracts), 4)

        built = sorted((self.out / "agents").glob("*.md"))
        self.assertEqual(len(built), len(contracts))

        for agent_md in built:
            fields = frontmatter(agent_md)
            self.assertEqual(fields["name"], agent_md.stem)
            self.assertNotIn("_", fields["name"], "agent name must be kebab-case")
            self.assertEqual(fields["tools"], build_plugins.AGENT_TOOLS)
            self.assertEqual(fields["disallowedTools"], build_plugins.AGENT_DISALLOWED_TOOLS)
            # Plugin agents reject these fields for security reasons.
            for rejected in ("mode", "permissionMode", "hooks", "mcpServers"):
                self.assertNotIn(rejected, fields, f"{agent_md.name}: {rejected} is not supported")

    def test_agent_contract_references_resolve_after_flattening(self) -> None:
        for agent_md in sorted((self.out / "agents").glob("*.md")):
            text = agent_md.read_text(encoding="utf-8")
            self.assertNotIn(
                "../../references/", text, f"{agent_md.name}: source-relative path survived"
            )
            targets = re.findall(r"`\$\{CLAUDE_PLUGIN_ROOT\}/([^`]+)`", text)
            self.assertTrue(targets, f"{agent_md.name}: no rewritten reference found")
            for target in targets:
                self.assertTrue(
                    (self.out / target).is_file(),
                    f"{agent_md.name}: rewritten reference {target} does not exist",
                )

    # -- shared documentation tree ----------------------------------------

    def test_documentation_tree_is_a_sibling_of_the_flat_skills(self) -> None:
        docs = self.out / "skills" / "_qdd-docs"
        self.assertEqual(
            len(list((docs / "knowledge-source" / "SkyDocs").rglob("ARCHITECTURE.md"))), 647
        )
        self.assertTrue((docs / "knowledge-source" / "flows" / "README.md").is_file())
        self.assertTrue(
            (docs / "knowledge-source" / "flows" / "mdp" / "payment-link-corpo.md").is_file()
        )
        self.assertTrue((docs / "standards" / "sky-delivery-destinations.md").is_file())
        self.assertTrue((docs / "memory" / "qdd-sky.md").is_file())
        self.assertTrue((docs / "memory" / "qdd-sky-beta.md").is_file())
        # This is the path skills actually use to reach the tree.
        self.assertTrue((self.out / "skills" / "sky-take-ticket" / ".." / "_qdd-docs").is_dir())

    def test_relative_references_resolve_inside_each_plugin(self) -> None:
        for skills_dir in [self.out / "skills", *self.out.glob("optional/*/skills")]:
            # Raises BuildError when a reference escapes the packaged closure.
            build_plugins.verify_closure(skills_dir, skills_dir.parent.name)

    def test_build_rejects_a_reference_outside_the_packaged_closure(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            skills = Path(temporary) / "skills"
            (skills / "sky-example").mkdir(parents=True)
            (skills / "sky-example" / "SKILL.md").write_text(
                "---\nname: sky-example\n---\n\nRead `../sky-absent/references/x.md`.\n",
                encoding="utf-8",
            )
            with self.assertRaises(build_plugins.BuildError):
                build_plugins.verify_closure(skills, "qdd-sky-example")

    # -- runtime manifests ------------------------------------------------

    def test_every_runtime_manifest_is_emitted_for_every_plugin(self) -> None:
        for spec in self.specs:
            plugin_dir = self.plugin_dir(spec)
            for runtime in ("claude", "codex"):
                manifest_path = plugin_dir / f".{runtime}-plugin" / "plugin.json"
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                self.assertEqual(manifest["name"], spec.name, f"{runtime}/{spec.name}")
                self.assertEqual(manifest["version"], VERSION, f"{runtime}/{spec.name}")
                self.assertEqual(manifest["description"], spec.description)
                if runtime == "codex":
                    # Claude discovers `skills/` by convention; Codex resolves
                    # it through an explicit manifest field.
                    self.assertEqual(manifest["skills"], "./skills/")

            # A runtime whose schema was never verified must not ship a manifest.
            for dropped in (".cursor-plugin", ".kimi-plugin"):
                self.assertFalse((plugin_dir / dropped).exists(), f"{spec.name}/{dropped}")

    def test_every_manifest_points_at_a_real_skills_directory(self) -> None:
        for spec in self.specs:
            plugin_dir = self.plugin_dir(spec)
            for manifest_path in plugin_dir.glob(".*-plugin/plugin.json"):
                declared = json.loads(manifest_path.read_text(encoding="utf-8")).get("skills")
                if declared:
                    self.assertTrue(
                        (plugin_dir / declared.lstrip("./")).is_dir(),
                        f"{manifest_path}: skills path does not exist",
                    )

    def test_opencode_entry_point_registers_the_bundled_skills(self) -> None:
        for spec in self.specs:
            plugin_dir = self.plugin_dir(spec)
            package = json.loads((plugin_dir / "package.json").read_text(encoding="utf-8"))
            self.assertEqual(package["name"], spec.name)
            self.assertEqual(package["version"], VERSION)
            self.assertEqual(package["type"], "module")

            entry = plugin_dir / package["main"]
            self.assertTrue(entry.is_file(), f"{spec.name}: package main does not exist")
            source = entry.read_text(encoding="utf-8")
            self.assertIn("config.skills.paths", source)
            # The path the plugin registers has to be the bundled skills dir.
            self.assertTrue((entry.parent / ".." / ".." / "skills").is_dir())

    def test_manifests_and_catalogs_carry_every_required_field(self) -> None:
        # The pipeline no longer installs the Claude CLI just to run
        # `claude plugin validate`, so the required-field check lives here.
        # Re-run `claude plugin validate build` by hand when a schema changes.
        for spec in self.specs:
            for manifest_path in self.plugin_dir(spec).glob(".*-plugin/plugin.json"):
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                for required in ("name", "description", "version"):
                    self.assertIn(required, manifest, f"{manifest_path}: missing {required}")
                self.assertRegex(manifest["name"], r"^[a-z0-9][a-z0-9-]*$")
                self.assertTrue(manifest["description"].strip())

        claude = json.loads(
            (self.out / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
        )
        for required in ("name", "owner", "plugins"):
            self.assertIn(required, claude, f"Claude catalog: missing {required}")

        codex = json.loads(
            (self.out / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8")
        )
        for required in ("name", "interface", "plugins"):
            self.assertIn(required, codex, f"Codex catalog: missing {required}")

        for catalog in (claude, codex):
            for entry in catalog["plugins"]:
                self.assertIn("name", entry)
                self.assertIn("source", entry)

    def test_marketplace_lists_every_plugin_at_its_built_path(self) -> None:
        marketplace = json.loads(
            (self.out / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
        )
        entries = {entry["name"]: entry for entry in marketplace["plugins"]}
        self.assertEqual(set(entries), {spec.name for spec in self.specs})
        for spec in self.specs:
            entry = entries[spec.name]
            self.assertEqual(entry["version"], VERSION)
            self.assertEqual(
                (self.out / entry["source"].lstrip("./")).resolve(),
                self.plugin_dir(spec).resolve(),
            )

    def test_codex_marketplace_lists_every_plugin_at_its_built_path(self) -> None:
        # This catalog is what makes `codex plugin marketplace add` reach the
        # branch without registering anything in the official Codex marketplace.
        marketplace = json.loads(
            (self.out / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8")
        )
        entries = {entry["name"]: entry for entry in marketplace["plugins"]}
        self.assertEqual(set(entries), {spec.name for spec in self.specs})

        for spec in self.specs:
            source = entries[spec.name]["source"]
            # `url` would make Codex clone the root; `local` resolves a path
            # relative to the marketplace, which is where the plugins already are.
            self.assertEqual(source["source"], "local", spec.name)
            self.assertEqual(
                (self.out / source["path"]).resolve(), self.plugin_dir(spec).resolve()
            )
            policy = entries[spec.name]["policy"]
            self.assertEqual(policy["installation"], "AVAILABLE")
            # The CLI rejects any other value; skills take credentials from the
            # runtime when they run, never at install time.
            self.assertIn(policy["authentication"], {"ON_INSTALL", "ON_USE"})

    def test_catalog_declares_exactly_one_core_plugin(self) -> None:
        self.assertEqual(len([spec for spec in self.specs if spec.is_core]), 1)

    # -- bootstrap --------------------------------------------------------

    def test_bootstrap_hook_is_valid_and_executable(self) -> None:
        hooks_dir = self.out / "hooks"
        hooks = json.loads((hooks_dir / "hooks.json").read_text(encoding="utf-8"))
        command = hooks["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        self.assertIn("${CLAUDE_PLUGIN_ROOT}", command)

        script = hooks_dir / "bootstrap-sky-ai.sh"
        self.assertTrue(script.stat().st_mode & 0o111, "hook script is not executable")
        self.assertEqual(subprocess.run(["bash", "-n", str(script)]).returncode, 0)

        for seeded in ("qdd.env.defaults", "preferences.md"):
            self.assertTrue((self.out / "config" / seeded).is_file())

        qdd_memory = self.out / "skills" / "_qdd-docs" / "memory" / "qdd-sky.md"
        self.assertTrue(qdd_memory.is_file())
        self.assertTrue(
            (self.out / "skills" / "_qdd-docs" / "memory" / "qdd-sky.index.json").is_file()
        )
        self.assertTrue(
            (self.out / "skills" / "_qdd-docs" / "memory" / "qdd-sky-beta.md").is_file()
        )

    def test_bootstrap_hook_seeds_once_and_preserves_existing_configuration(self) -> None:
        with tempfile.TemporaryDirectory() as workspace:
            environment = {
                "CLAUDE_PROJECT_DIR": workspace,
                "CLAUDE_PLUGIN_ROOT": str(self.out),
                "PATH": "/usr/bin:/bin",
            }
            script = str(self.out / "hooks" / "bootstrap-sky-ai.sh")
            self.assertEqual(subprocess.run([script], env=environment).returncode, 0)

            preferences = Path(workspace) / ".sky-ai" / "preferences.md"
            self.assertTrue(preferences.is_file())
            preferences.write_text("user choice", encoding="utf-8")

            memory_dir = Path(workspace) / ".sky-ai" / "memory"
            managed_memory = memory_dir / "qdd-sky.md"
            managed_index = memory_dir / "qdd-sky.index.json"
            user_memory = memory_dir / "user.md"
            packaged_memory = self.out / "skills" / "_qdd-docs" / "memory" / "qdd-sky.md"
            packaged_index = (
                self.out / "skills" / "_qdd-docs" / "memory" / "qdd-sky.index.json"
            )
            self.assertEqual(
                managed_memory.read_text(encoding="utf-8"),
                packaged_memory.read_text(encoding="utf-8"),
            )
            self.assertEqual(managed_index.read_bytes(), packaged_index.read_bytes())
            managed_memory.write_text("old QDD seed", encoding="utf-8")
            managed_index.write_text("{}\n", encoding="utf-8")
            user_memory.write_text("user memory", encoding="utf-8")

            self.assertEqual(subprocess.run([script], env=environment).returncode, 0)
            self.assertEqual(preferences.read_text(encoding="utf-8"), "user choice")
            self.assertEqual(user_memory.read_text(encoding="utf-8"), "user memory")
            self.assertEqual(
                managed_memory.read_text(encoding="utf-8"),
                packaged_memory.read_text(encoding="utf-8"),
            )
            self.assertEqual(managed_index.read_bytes(), packaged_index.read_bytes())

    def test_installed_retriever_uses_packaged_memory_and_preserves_siblings(self) -> None:
        retriever = (
            self.out
            / "skills"
            / "sky-retrieve-memory"
            / "scripts"
            / "retrieve_memory.py"
        )
        self.assertTrue(retriever.stat().st_mode & 0o111)
        with tempfile.TemporaryDirectory() as workspace:
            memory_dir = Path(workspace) / ".sky-ai" / "memory"
            memory_dir.mkdir(parents=True)
            personal = memory_dir / "personal.md"
            personal.write_bytes(b"personal memory\n")
            (memory_dir / "qdd-sky.md").write_text("stale\n", encoding="utf-8")
            (memory_dir / "qdd-sky.index.json").write_text("{}\n", encoding="utf-8")

            result = subprocess.run(
                [
                    "python3",
                    str(retriever),
                    "--workflow",
                    "sky-investigate-issue",
                    "--query",
                    "pantalla vacia error 500",
                    "--workspace",
                    workspace,
                ],
                check=True,
                capture_output=True,
                text=True,
            )

            packaged = self.out / "skills" / "_qdd-docs" / "memory"
            self.assertIn("### Model user-visible states explicitly", result.stdout)
            self.assertNotIn("# QDD Sky memory", result.stdout)
            self.assertEqual(personal.read_bytes(), b"personal memory\n")
            for name in ("qdd-sky.md", "qdd-sky.index.json"):
                self.assertEqual(
                    (memory_dir / name).read_bytes(),
                    (packaged / name).read_bytes(),
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
