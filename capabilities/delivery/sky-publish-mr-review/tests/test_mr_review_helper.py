import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "scripts" / "mr-review-helper.sh"


class MrReviewHelperTest(unittest.TestCase):
    def test_shell_syntax(self):
        subprocess.run(["bash", "-n", str(SCRIPT)], check=True)

    def test_rejects_ambiguous_iid(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / "glab"
            fake.write_text("#!/bin/sh\nexit 1\n")
            fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
            env = {**os.environ, "PATH": f"{tmp}:{os.environ['PATH']}"}
            result = subprocess.run(
                ["bash", str(SCRIPT), "inspect", "123"],
                env=env,
                text=True,
                capture_output=True,
            )
            self.assertEqual(2, result.returncode)
            self.assertIn("full GitLab", result.stderr)

    def test_skill_requires_exact_head_for_post(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        helper = SCRIPT.read_text(encoding="utf-8")
        self.assertIn("<expected-head-sha> <approved-body-sha256>", skill)
        self.assertIn("MR head changed", helper)
        self.assertIn("review body changed", helper)
        self.assertIn('publication: "EXISTING"', helper)
        self.assertIn("notes/${note_id}", helper)


if __name__ == "__main__":
    unittest.main()
