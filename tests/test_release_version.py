import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "resolve_release_version", ROOT / "scripts" / "resolve_release_version.py"
)
release_version = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(release_version)


class ReleaseVersionTests(unittest.TestCase):
    def test_seed_is_used_for_the_first_publication(self) -> None:
        self.assertEqual(release_version.resolve("0.2.0", [], "minor"), "0.2.0")

    def test_minor_is_the_default_release_progression(self) -> None:
        self.assertEqual(
            release_version.resolve("0.2.0", ["0.2.0"], "minor"), "0.3.0"
        )

    def test_major_and_patch_can_be_requested(self) -> None:
        self.assertEqual(
            release_version.resolve("0.2.0", ["1.4.7"], "major"), "2.0.0"
        )
        self.assertEqual(
            release_version.resolve("0.2.0", ["1.4.7"], "patch"), "1.4.8"
        )

    def test_highest_published_version_is_always_used(self) -> None:
        self.assertEqual(
            release_version.resolve(
                "0.2.0", ["0.9.0", "1.1.0", "1.0.8"], "minor"
            ),
            "1.2.0",
        )

    def test_invalid_versions_are_rejected(self) -> None:
        for value in ("v1.2.3", "1.2", "1.2.3-beta", "01.2.3"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                release_version.resolve("0.2.0", [value], "minor")


if __name__ == "__main__":
    unittest.main()
