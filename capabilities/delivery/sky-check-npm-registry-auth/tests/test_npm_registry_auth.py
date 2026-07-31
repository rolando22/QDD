import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "scripts" / "check-npm-registry-auth.sh"


class NpmRegistryAuthTest(unittest.TestCase):
    def command(self, operation, npmrc, *extra, env=None):
        return subprocess.run(
            [
                "bash", str(SCRIPT), operation,
                "--npmrc", str(npmrc),
                "--scope", "@portable",
                "--registry-url", "https://registry.example.invalid/npm/",
                "--token-env", "PORTABLE_NPM_TOKEN",
                *extra,
            ],
            text=True,
            capture_output=True,
            env=env,
        )

    def test_preview_apply_and_check_never_persist_token(self):
        with tempfile.TemporaryDirectory() as tmp:
            npmrc = Path(tmp) / ".npmrc"
            npmrc.write_text("save-exact=true\n@other:registry=https://other.invalid/\n")
            env = {**os.environ, "PORTABLE_NPM_TOKEN": "secret-value-must-not-leak"}

            preview = self.command("preview", npmrc, env=env)
            self.assertEqual(0, preview.returncode, preview.stderr)
            self.assertNotIn(env["PORTABLE_NPM_TOKEN"], preview.stdout)
            approved = re.search(r"preview SHA-256: ([0-9a-f]{64})", preview.stdout).group(1)

            applied = self.command("apply", npmrc, "--approved-preview-sha256", approved, env=env)
            self.assertEqual(0, applied.returncode, applied.stderr)
            content = npmrc.read_text()
            self.assertIn("save-exact=true", content)
            self.assertIn("@other:registry=https://other.invalid/", content)
            self.assertIn("@portable:registry=https://registry.example.invalid/npm/", content)
            self.assertIn("${PORTABLE_NPM_TOKEN}", content)
            self.assertNotIn(env["PORTABLE_NPM_TOKEN"], content)

            checked = self.command("check", npmrc, env=env)
            self.assertIn("STATUS=READY", checked.stdout)

    def test_apply_rejects_unapproved_preview(self):
        with tempfile.TemporaryDirectory() as tmp:
            npmrc = Path(tmp) / ".npmrc"
            npmrc.write_text("save-exact=true\n")
            env = {**os.environ, "PORTABLE_NPM_TOKEN": "secret"}
            result = self.command("apply", npmrc, "--approved-preview-sha256", "0" * 64, env=env)
            self.assertEqual(4, result.returncode)
            self.assertEqual("save-exact=true\n", npmrc.read_text())

    def test_shell_syntax(self):
        subprocess.run(["bash", "-n", str(SCRIPT)], check=True)


if __name__ == "__main__":
    unittest.main()
