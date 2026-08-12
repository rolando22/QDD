from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]


class MicrofrontendContractTests(unittest.TestCase):
    def test_runtime_identity_and_environment_rules_are_explicit(self) -> None:
        knowledge = (ROOT / "references" / "microfrontend-knowledge.md").read_text(
            encoding="utf-8"
        )

        for marker in (
            'libraryTarget: "system"',
            "Everything listed in `externals`",
            "APP_IMPORT_BUCKET",
            "SKY_APP_ENVIRONMENT",
            "package.json name",
            "web-apps-layout.html",
            "SystemJS import-map key",
        ):
            self.assertIn(marker, knowledge)

    def test_qa_shell_origin_is_not_inferred_from_local_bundle(self) -> None:
        recipes = (ROOT / "references" / "local-override-recipes.md").read_text(
            encoding="utf-8"
        )

        self.assertIn("QA shell with a localhost bundle", recipes)
        self.assertIn("does not make the browser page origin `localhost`", recipes)
        self.assertIn("Do not add `localhost` to backend CORS", recipes)

    def test_recipe_d_declares_the_design_system_publication_exception(self) -> None:
        recipes = (ROOT / "references" / "local-override-recipes.md").read_text(
            encoding="utf-8"
        )
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")

        self.assertIn("Publication rule for this recipe (explicit exception)", recipes)
        # When the request authorizes the publication.
        self.assertIn("end-to-end", recipes)
        self.assertIn("prove registry consumption", recipes)
        # What may be published and where the values come from.
        self.assertIn("pre-release publication of", recipes)
        self.assertIn("script, registry, version,", recipes)
        # Read-back confirmation.
        self.assertIn("Read-back confirmation", recipes)
        # Restoration of local testing changes.
        self.assertIn("Restoration", recipes)
        # Explicit out-of-scope actions.
        self.assertIn("Still out of scope", recipes)
        self.assertIn("stable/clean-semver release", recipes)

        # The owner contract acknowledges the same exception.
        self.assertIn("publication exception", skill)
        self.assertIn("confirmed by read-back", skill)


if __name__ == "__main__":
    unittest.main()
