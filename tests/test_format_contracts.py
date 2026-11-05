#!/usr/bin/env python3

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "contracts" / "format-contracts.json"

# Generated plugin packages under `build/` are copies of the source packages.
# Scanning them would double-count every skill in these repository-wide sweeps.
IGNORED_PARTS = {".git", "build", "__pycache__"}


def is_source(path: Path) -> bool:
    return IGNORED_PARTS.isdisjoint(path.parts)


def assert_ordered(test: unittest.TestCase, text: str, markers: list[str]) -> None:
    positions = []
    for marker in markers:
        test.assertIn(marker, text, f"missing golden marker: {marker}")
        positions.append(text.index(marker))
    test.assertEqual(positions, sorted(positions), f"markers out of order: {markers}")


class FormatContractRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
        cls.packages = cls.registry["packages"]

    def test_inline_qa_result_shapes_match_canonical_templates(self) -> None:
        owner = ROOT / "capabilities/qa/sky-run-tests"
        skill = (owner / "SKILL.md").read_text(encoding="utf-8")
        for tool, fence in (("Browser", "```"), ("Curl", "````")):
            with self.subTest(tool=tool):
                pattern = rf"{tool} result shape:\n\n{fence}markdown\n(.*?){fence}"
                match = re.search(pattern, skill, re.DOTALL)
                self.assertIsNotNone(match, f"missing explicit {tool} result shape")
                canonical = (owner / "templates" / f"{tool.lower()}-result.md").read_text(
                    encoding="utf-8"
                )
                self.assertEqual(match.group(1).strip(), canonical.strip())

    def test_registry_covers_every_public_package_exactly_once(self) -> None:
        discovered = {}
        for skill_file in ROOT.glob("**/SKILL.md"):
            if not is_source(skill_file):
                continue
            text = skill_file.read_text(encoding="utf-8")
            match = re.search(r"(?m)^name:\s*([a-z0-9-]+)\s*$", text)
            self.assertIsNotNone(match, f"missing name frontmatter: {skill_file}")
            name = match.group(1)
            self.assertNotIn(name, discovered, f"duplicate public package name: {name}")
            discovered[name] = skill_file.parent.relative_to(ROOT).as_posix()

        self.assertEqual(len(discovered), len(self.packages))
        self.assertEqual(set(discovered), set(self.packages))
        for name, relative_path in discovered.items():
            self.assertEqual(self.packages[name]["path"], relative_path)

    def test_each_registry_entry_has_a_valid_owner_and_mode(self) -> None:
        exact_count = 0
        none_count = 0

        for name, entry in self.packages.items():
            package_dir = ROOT / entry["path"]
            skill_file = package_dir / "SKILL.md"
            self.assertTrue(skill_file.is_file(), f"{name}: missing SKILL.md")
            skill = skill_file.read_text(encoding="utf-8")
            self.assertRegex(skill, rf"(?m)^name:\s*{re.escape(name)}\s*$")
            self.assertIn(entry["mode"], {"exact", "none"})

            if entry["mode"] == "exact":
                exact_count += 1
                self.assertTrue(entry["contracts"], f"{name}: exact mode without contracts")
                for contract in entry["contracts"]:
                    contract_file = package_dir / contract
                    self.assertTrue(
                        contract_file.is_file(),
                        f"{name}: missing declared contract {contract}",
                    )
                    self.assertIn(
                        contract,
                        skill,
                        f"{name}: SKILL.md does not explicitly load {contract}",
                    )
                    self.assertGreater(
                        len(contract_file.read_text(encoding="utf-8").strip()),
                        80,
                        f"{name}: declared contract is effectively empty",
                    )
            else:
                none_count += 1
                self.assertEqual(entry["contracts"], [], f"{name}: none mode has contracts")

        self.assertEqual(exact_count, 56)
        self.assertEqual(none_count, 11)

    def test_catalog_names_every_registered_public_package(self) -> None:
        catalog = (ROOT / "docs" / "CATALOG.md").read_text(encoding="utf-8")
        for name in self.packages:
            self.assertIn(f"`{name}`", catalog, f"catalog is missing {name}")

    def test_catalog_explains_public_ownership_in_spanish(self) -> None:
        catalog = (ROOT / "docs" / "CATALOG.md").read_text(encoding="utf-8")
        for heading in [
            "# Glosario operativo de QDD Sky",
            "## Cómo leer las piezas",
            "## Workflows: resultados completos",
            "## Capabilities de delivery y código",
            "## Capabilities de QA",
            "## Capabilities de runtime e investigación",
            "## Capabilities de release y promoción",
            "## Capabilities de control independiente, conocimiento y reportes",
            "## Agentes empaquetados",
            "## Autoridad y continuidad",
        ]:
            self.assertIn(heading, catalog)

        for term in [
            "Responsabilidad",
            "Límite y continuidad",
            "Capability dueña",
            "el workflow es dueño de que el flujo se complete",
        ]:
            self.assertIn(term, catalog)

        for workflow, terminal in {
            "sky-take-ticket": "MR_READY",
            "sky-investigate-issue": "INVESTIGATED",
            "sky-verify-change": "PASS",
            "sky-fix-qa-findings": "RETEST_READY",
            "sky-prepare-release": "RELEASE_READY",
        }.items():
            self.assertIn(f"### `{workflow}`", catalog)
            self.assertIn(terminal, catalog)

        architecture = (ROOT / "docs" / "ARCHITECTURE.md").read_text(encoding="utf-8")
        self.assertIn("operational\nglossary in `docs/CATALOG.md`", architecture)

    def test_every_declared_dependency_resolves_to_a_public_package(self) -> None:
        for dependency_file in ROOT.glob("**/dependencies.txt"):
            if not is_source(dependency_file):
                continue
            for line in dependency_file.read_text(encoding="utf-8").splitlines():
                dependency = line.strip()
                if not dependency or dependency.startswith("#"):
                    continue
                self.assertIn(
                    dependency,
                    self.packages,
                    f"{dependency_file.relative_to(ROOT)}: unknown dependency {dependency}",
                )

    def test_embedded_knowledge_source_has_the_complete_portable_tree(self) -> None:
        knowledge_root = ROOT / "docs" / "knowledge-source" / "SkyDocs"
        documents = sorted(knowledge_root.rglob("ARCHITECTURE.md"))

        self.assertEqual(len(documents), 647)
        self.assertTrue(all(document.is_file() for document in documents))
        self.assertTrue(all(not document.is_symlink() for document in documents))
        self.assertTrue(
            all(len(document.read_text(encoding="utf-8").strip()) > 500 for document in documents)
        )
        self.assertFalse((knowledge_root / "sky_airline" / "frontends" / "frontends").exists())
        for document in documents:
            text = document.read_text(encoding="utf-8")
            self.assertNotIn("/" + "Users/", text, str(document.relative_to(ROOT)))
            self.assertNotRegex(text, r"(?i)obsidian|SkyWorkflow")

        package = ROOT / "capabilities" / "assurance" / "sky-consult-knowledge-source"
        skill = (package / "SKILL.md").read_text(encoding="utf-8")
        contract = (package / "references" / "knowledge-source-contract.md").read_text(
            encoding="utf-8"
        )
        installer = (ROOT / "INSTALL.md").read_text(encoding="utf-8")
        for text in (skill, contract):
            self.assertIn("../../../docs/knowledge-source/SkyDocs", text)
            self.assertIn("../_qdd-docs/knowledge-source/SkyDocs", text)
            self.assertNotIn("SKY_KNOWLEDGE_ROOT", text)
            self.assertNotIn("knowledge_root", text)
        self.assertIn("RUNTIME/_qdd-docs/knowledge-source", installer)
        self.assertIn("knowledge-tree document", installer)

    def test_technical_spec_keeps_the_canonical_twelve_sections(self) -> None:
        text = (
            ROOT
            / "capabilities/delivery/sky-generate-technical-spec/templates/technical-spec.md"
        ).read_text(encoding="utf-8")
        headings = [
            "# Especificación Técnica: [Nombre del Proyecto/Feature]",
            "## 1. Resumen Ejecutivo",
            "## 2. Contexto y Objetivos",
            "## 3. Actores y Usuarios",
            "## 4. Requerimientos Funcionales",
            "## 5. Requerimientos No Funcionales",
            "## 6. Flujos Principales",
            "## 7. Entidades y Datos",
            "## 8. Integraciones y Dependencias",
            "## 9. Supuestos y Decisiones Tomadas",
            "## 10. Puntos Abiertos y Preguntas",
            "## 11. Criterios de Aceptación",
            "## 12. Estimación de Complejidad",
        ]
        assert_ordered(self, text, headings)
        self.assertEqual(re.findall(r"(?m)^## ", text), ["## "] * 12)

    def test_portable_sources_have_no_personal_defaults(self) -> None:
        forbidden = {
            "personal name": re.compile("er" + "ick", re.IGNORECASE),
            "absolute user path": re.compile("/" + "Users/"),
        }
        text_suffixes = {
            "",
            ".md",
            ".json",
            ".py",
            ".sh",
            ".txt",
            ".yaml",
            ".yml",
            ".toml",
            ".defaults",
        }

        violations = []
        for path in ROOT.rglob("*"):
            if not path.is_file() or not is_source(path) or path.suffix not in text_suffixes:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for label, pattern in forbidden.items():
                if pattern.search(text):
                    violations.append(f"{path.relative_to(ROOT)}: {label}")

        self.assertEqual(violations, [])

    def test_architecture_contract_keeps_the_canonical_section_order(self) -> None:
        text = (
            ROOT
            / "capabilities/assurance/sky-document-repository-architecture/references"
            / "architecture-output-contract.md"
        ).read_text(encoding="utf-8")
        assert_ordered(
            self,
            text,
            [
                "## Document traceability",
                "## Evidence basis",
                "## Position in the system",
                "## Stack",
                "## Use Cases",
                "## HTTP API",
                "## RabbitMQ",
                "## MongoDB database",
                "## External dependencies (HTTP)",
                "## Feature Flags",
                "## Cron Jobs",
                "## Environment variables",
                "## Main structure",
                "## CustomEvents",
                "## Main flow",
                "## Local setup",
                "## Special notes",
                "## Detected problems",
            ],
        )

    def test_mr_body_keeps_exact_headings_and_order(self) -> None:
        contract = (
            ROOT
            / "capabilities/delivery/sky-create-mr/references/mr-description-contract.md"
        ).read_text(encoding="utf-8")
        script = (
            ROOT / "capabilities/delivery/sky-create-mr/scripts/create-mr.sh"
        ).read_text(encoding="utf-8")
        renderer = (
            ROOT / "capabilities/delivery/sky-create-mr/scripts/render-description.sh"
        ).read_text(encoding="utf-8")
        markers = ["## 📌 Descripción", "## 🔗 Enlace a la incidencia"]
        assert_ordered(self, contract, markers)
        assert_ordered(self, renderer, markers)
        for marker in markers:
            self.assertIn(marker, renderer)
        self.assertIn("[Jira - ${ticket}]", renderer)
        self.assertIn("render-description.sh", script)

    def test_mr_review_keeps_canonical_format_and_separate_publication_authority(self) -> None:
        contract = (
            ROOT
            / "capabilities/delivery/sky-review-code-change/references/review-output-contract.md"
        ).read_text(encoding="utf-8")
        assert_ordered(
            self,
            contract,
            [
                "## Code Review — [Change name / VC-XXX]",
                "### ✅ What's good",
                "### 🧭 Evidence map",
                "### 🔴 Critical (blocks the merge)",
                "### 🟡 Important (should be fixed before prod)",
                "### 🟢 Suggestions (nice-to-have)",
                "### Summary",
                "### Next recommended skill",
            ],
        )
        publisher = (
            ROOT / "capabilities/delivery/sky-publish-mr-review/SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertIn("¿Publico esta revisión como comentario en <project>!<iid>?", publisher)
        self.assertIn("explicit approval", publisher)
        self.assertIn("Read back comment ID", publisher)

    def test_qa_publication_keeps_the_exact_four_field_block(self) -> None:
        text = (
            ROOT
            / "capabilities/qa/sky-publish-qa-evidence/references"
            / "jira-publication-contract.md"
        ).read_text(encoding="utf-8")
        assert_ordered(
            self,
            text,
            ["**Escenario:**", "**Pasos:**", "**Resultado:**", "**Evidencia:**"],
        )
        self.assertIn("inline Jira media", text)
        self.assertIn("Evidencia Jira: DONE", text)

    def test_qa_plan_results_and_summary_keep_their_golden_shapes(self) -> None:
        files_and_markers = {
            "capabilities/qa/sky-plan-tests/templates/test-plan.md": [
                "# Test Plan - [Feature Name]",
                "## Environment Profile",
                "## Evidence Conventions",
                "## Test Data Setup",
                "## Case Summary",
                "## Group N - [Name]",
                "## Execution Checklist",
                "## Environment Variables",
            ],
            "capabilities/qa/sky-run-tests/templates/browser-result.md": [
                "# TC-XX - [Descripción]",
                "**Estado general:**",
                "**Evidencia Jira:**",
                "## Evidencia de red",
                "## Screenshots",
                "## Criterios de aceptación",
                "## Conclusión",
            ],
            "capabilities/qa/sky-run-tests/templates/curl-result.md": [
                "# TC-XX - [Descripción]",
                "**Estado general:**",
                "**Evidencia Jira:**",
                "## Respuesta HTTP",
                "## Verificaciones del script",
                "## Estado en base de datos",
                "## Criterios de aceptación",
                "## Conclusión",
            ],
            "capabilities/qa/sky-run-tests/templates/qa-summary.md": [
                "# QA Summary - [Feature Name]",
                "## Stats",
                "## Results Table",
                "## Omitted by Environment",
                "## Blockers and Critical Observations",
                "## Manual Verification Pending",
                "## Recommended Next Steps",
                "## Recommended Next Skill",
            ],
            "capabilities/qa/sky-run-tests/templates/bug-report.md": [
                "# BUG-TC-XX — [Título descriptivo]",
                "## Descripción",
                "## Pasos para reproducir",
                "## Comportamiento esperado",
                "## Comportamiento actual",
                "## Evidencia",
                "## Límite confirmado",
                "## Criterio de resolución",
            ],
            "capabilities/qa/sky-run-tests/templates/regression-report.md": [
                "# Reporte de Regresión — [Feature/cambio]",
                "## Alcance de regresión",
                "## Regresiones detectadas",
                "## Observaciones sin confirmar",
                "## Cobertura",
                "## Conclusión",
            ],
            "capabilities/qa/sky-run-tests/templates/rollback-report.md": [
                "# Rollback Report de datos de prueba — [Feature/cambio]",
                "## Modificaciones realizadas",
                "## Limpieza y restauración",
                "## Verificación final",
                "## Pendiente",
            ],
        }
        for relative_path, markers in files_and_markers.items():
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            assert_ordered(self, text, markers)

    def test_jira_step_keeps_org_standard_dynamic_owner_and_backlog(self) -> None:
        text = (
            ROOT
            / "capabilities/release/sky-create-jira-deploy-step/references"
            / "jira-step-contract.md"
        ).read_text(encoding="utf-8")
        self.assertIn("Atlassian MCP account identity is the first owner source", text)
        self.assertIn("ask the user once", text)
        self.assertIn("jira_step_owner_account_id", text)
        self.assertIn("| Repo | Tag | Changelog | Historias |", text)
        self.assertIn("Description:\nHistorias:\n", text)
        self.assertIn("Estado inicial: Backlog", text)
        self.assertIn("¿Creo este Step exacto en Jira?", text)
        self.assertIn("project `QA`", text)
        self.assertIn("default parent `QA-728`", text)
        self.assertIn("customfield_11013", text)
        self.assertIn("site `skyagile.atlassian.net`", text)
        self.assertNotRegex(text, r"(?i)default owner|owner default")

    def test_delivery_destinations_keep_stable_org_values_without_identity(self) -> None:
        standard = (ROOT / "docs/standards/sky-delivery-destinations.md").read_text(
            encoding="utf-8"
        )
        for marker in [
            "Project: `QA` — `Despliegue de Pasos`",
            "Default parent: `QA-728` — `Ventas & Cross`",
            "`customfield_11013` — `Criticidad`",
            "Space ID: `33293`",
            "Parent page ID: `3565158405`",
            "Project: `VC`",
            "Canonical association field: `fixVersion`",
            "Release naming convention: `[VENTAS] <iniciativa>`",
        ]:
            self.assertIn(marker, standard)
        self.assertIn("has no library default", standard)
        self.assertNotRegex(standard, r"(?i)er" + "ick")

    def test_jira_release_record_manifest_and_commit_trailers_are_complete(self) -> None:
        release_contract = (
            ROOT
            / "capabilities/release/sky-manage-jira-release/references/jira-release-contract.md"
        ).read_text(encoding="utf-8")
        commit_contract = (
            ROOT
            / "capabilities/delivery/sky-commit-changes/references/commit-message-contract.md"
        ).read_text(encoding="utf-8")
        markers = [
            "Jira-Release:",
            "Jira-Release-Id:",
            "Jira-Release-Url:",
            "Epic:",
            "Refs:",
            "Deploy-Scope:",
            "Config-Change:",
            "RabbitMQ-Change:",
            "DB-Change:",
        ]
        assert_ordered(self, release_contract, markers)
        assert_ordered(self, commit_contract, markers)
        self.assertIn("## Partial-release manifest", release_contract)
        self.assertIn("baseTagSource: prod | stage-candidate | manual", release_contract)
        self.assertIn("promotable: yes | no", release_contract)

    def test_sky_review_and_diagnostic_rules_are_loaded(self) -> None:
        review = (
            ROOT / "capabilities/delivery/sky-review-code-change/SKILL.md"
        ).read_text(encoding="utf-8")
        checklist = (
            ROOT
            / "capabilities/delivery/sky-review-code-change/references/sky-review-checklist.md"
        ).read_text(encoding="utf-8")
        sabre = (
            ROOT / "capabilities/runtime/sky-triage-sabre/SKILL.md"
        ).read_text(encoding="utf-8")
        discovery = (
            ROOT / "capabilities/runtime/sky-triage-sabre/references/discovery.md"
        ).read_text(encoding="utf-8")
        dql = (
            ROOT / "capabilities/runtime/sky-query-dynatrace/references/dql-recipes.md"
        ).read_text(encoding="utf-8")
        self.assertIn("references/sky-review-checklist.md", review)
        for marker in ["TestBed.solitary()", "Mocked<T>", "Promise.all()", "DLX/DLQ"]:
            self.assertIn(marker, checklist)
        self.assertIn("references/discovery.md", sabre)
        self.assertIn("P0", discovery)
        self.assertIn("ERR.SSW.PRICING.UNABLE_TO_REPRICE", dql)
        self.assertIn("Network and provider intermittency family", dql)

    def test_current_product_docs_describe_present_state_only(self) -> None:
        product_docs = [
            ROOT / "README.md",
            ROOT / "INSTALL.md",
            ROOT / "CONTRIBUTING.md",
            ROOT / "docs/ARCHITECTURE.md",
            ROOT / "docs/CATALOG.md",
            ROOT / "docs/FORMAT_CONTRACTS.md",
        ]
        forbidden = [
            "external " + "maintenance workflow",
            "Migration from the " + "legacy",
            "only shareable " + "runtime content",
            "outside " + "QDD",
        ]
        for path in product_docs:
            text = path.read_text(encoding="utf-8")
            for marker in forbidden:
                self.assertNotIn(marker, text, f"{path.relative_to(ROOT)}: {marker}")

    def test_skills_do_not_repeat_repository_language_policy(self) -> None:
        repeated_policy = (
            "Write user-facing responses and generated artifacts in neutral "
            "Spanish unless the user requests another language."
        )
        for path in ROOT.rglob("SKILL.md"):
            if not is_source(path):
                continue
            self.assertNotIn(repeated_policy, path.read_text(encoding="utf-8"))

    def test_claude_install_materializes_only_declared_argument_hints(self) -> None:
        installer = (ROOT / "INSTALL.md").read_text(encoding="utf-8")
        self.assertIn("### Claude invocation hints", installer)
        self.assertIn("argument-hint: <exact hint>", installer)
        self.assertIn("Never infer a hint", installer)
        self.assertIn("do not inject Claude-only frontmatter", installer)

        expected = {
            "capabilities/assurance/sky-audit-gitlab-vulnerabilities/SKILL.md":
                "<project-id-or-path> [report-type] [severity] [output]",
            "capabilities/assurance/sky-document-repository-architecture/SKILL.md":
                "<repository-name-or-path> [--github-pr]",
            "capabilities/assurance/sky-document-cross-repository-flow/SKILL.md":
                "<flow-name> [--domain <owner-domain>] [--update]",
            "capabilities/delivery/sky-find-gitlab-repo/SKILL.md":
                "<search-term> [list|table|web|clone] [limit]",
            "capabilities/delivery/sky-check-npm-registry-auth/SKILL.md":
                "check|preview|apply --npmrc <path> --scope <@scope> "
                "--registry-url <url> [--token-env <name>]",
            "capabilities/qa/sky-assess-qa-evidence/SKILL.md":
                "<path-to-results-dir>",
            "capabilities/qa/sky-plan-tests/SKILL.md":
                "<path-to-spec> [--tool browser|curl] [--env local|qa|stage|prod]",
            "capabilities/qa/sky-run-tests/SKILL.md":
                "<path-to-test-plan-or-manifest> [--tool agent-browser|playwright|curl]",
            "capabilities/runtime/sky-inspect-k8s-workload/SKILL.md":
                "<namespace/workload | correlator> [QA|STAGE|TSTS]",
            "capabilities/runtime/sky-triage-sabre/SKILL.md":
                "'<log/error/servicio/trace_id>'",
            "workflows/sky-fix-qa-findings/SKILL.md":
                "<summary-or-iteration> [--iteracion N] [--solo ID,...] "
                "[--dry-run] [--resume] [--close]",
            "workflows/sky-take-ticket/SKILL.md":
                "<ticket | plan-path> [--fase N | --sprint N] [--paso N[.M]] "
                "[--dry-run] [--close] [--resume]",
        }
        for relative_path, hint in expected.items():
            skill = (ROOT / relative_path).read_text(encoding="utf-8")
            self.assertIn(f"- Argument hint: `{hint}`", skill)

            frontmatter = skill.split("---", 2)[1]
            self.assertNotIn("argument-hint:", frontmatter)

    def test_release_artifacts_keep_their_primary_golden_markers(self) -> None:
        files_and_markers = {
            "capabilities/release/sky-write-release-notes/references/release-notes-contract.md": [
                "## Tickets incluidos",
                "## Repositorios afectados",
                "## Merge Requests",
                "## Commits incluidos",
            ],
            "capabilities/release/sky-write-deploy-doc/references/deploy-document-contract.md": [
                "# Issues Relacionados",
                "# Microservicios Involucrados",
                "# Orden de Deploy",
                "# Colas RabbitMQ Afectadas",
            ],
            "capabilities/release/sky-manage-release-tag/references/release-tag-contract.md": [
                "Tag:",
                "Message:",
                "Previous ref:",
                "Validation:",
            ],
            "capabilities/release/sky-verify-release/references/release-verification-report.md": [
                "## Identidad",
                "## Confirmado",
                "## Contradicho",
                "## Evidencia faltante",
                "## Validaciones",
                "## Veredicto",
            ],
        }
        for relative_path, markers in files_and_markers.items():
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            assert_ordered(self, text, markers)

    def test_workflows_depend_on_format_owners_instead_of_redefining_them(self) -> None:
        expected_dependencies = {
            "workflows/sky-prepare-release/dependencies.txt": [
                "sky-create-jira-deploy-step",
                "sky-manage-jira-release",
                "sky-write-release-notes",
                "sky-manage-release-tag",
                "sky-verify-release",
            ],
            "workflows/sky-verify-change/dependencies.txt": [
                "sky-plan-tests",
                "sky-run-tests",
                "sky-assess-qa-evidence",
                "sky-publish-qa-evidence",
            ],
            "workflows/sky-take-ticket/dependencies.txt": [
                "sky-consult-knowledge-source",
                "sky-manage-jira-release",
                "sky-create-mr",
                "sky-run-local-validation",
            ],
        }
        for relative_path, dependencies in expected_dependencies.items():
            text = (ROOT / relative_path).read_text(encoding="utf-8")
            for dependency in dependencies:
                self.assertIn(dependency, text, f"{relative_path}: missing {dependency}")


class ArchitectureFollowupAndPciContractTests(unittest.TestCase):
    def test_architecture_pr_is_explicit_and_workflow_owned(self) -> None:
        capability = (
            ROOT / "capabilities/assurance/sky-document-repository-architecture/SKILL.md"
        ).read_text(encoding="utf-8")
        workflow = (ROOT / "workflows/sky-take-ticket/SKILL.md").read_text(
            encoding="utf-8"
        )
        dependencies = (ROOT / "workflows/sky-take-ticket/dependencies.txt").read_text(
            encoding="utf-8"
        )

        self.assertIn("sky-document-repository-architecture", dependencies.splitlines())
        self.assertIn("<repository-name-or-path> [--github-pr]", capability)
        self.assertIn("An installed runtime's", capability)
        self.assertIn("explicit request for its GitHub PR", capability)
        self.assertIn("material documented fact changed", workflow)
        self.assertIn("--github-pr", workflow)

    def test_pci_notice_is_final_and_points_to_cab_not_architecture(self) -> None:
        contract = (
            ROOT / "workflows/sky-take-ticket/references/delivery-output-contract.md"
        ).read_text(encoding="utf-8")
        workflow = (ROOT / "workflows/sky-take-ticket/SKILL.md").read_text(
            encoding="utf-8"
        )

        self.assertLess(contract.index("PENDIENTE JIRA RELEASE"), contract.index("ALERTA PCI"))
        self.assertIn("last block", contract)
        self.assertIn("/pages/3990847494/Comit+Consultivo+de+Cambios+CAB", contract)
        self.assertNotIn("ARCHITECTURE.md", contract.split("ALERTA PCI", 1)[1])
        self.assertIn("`pci` path segment", workflow)
        self.assertIn("does not\n    claim the documentation is missing or create it", workflow)


if __name__ == "__main__":
    unittest.main()
