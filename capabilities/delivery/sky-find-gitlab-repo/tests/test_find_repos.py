from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "find-repos.sh"


class FindReposTests(unittest.TestCase):
    def environment(self, root: Path, projects: list[dict[str, object]]) -> dict[str, str]:
        bin_dir = root / "bin"
        bin_dir.mkdir()
        response = root / "projects.json"
        response.write_text(json.dumps(projects), encoding="utf-8")

        glab = bin_dir / "glab"
        glab.write_text(
            "#!/bin/sh\ncat \"$GLAB_RESPONSE_FILE\"\n",
            encoding="utf-8",
        )
        glab.chmod(0o755)

        opener = bin_dir / "xdg-open"
        opener.write_text(
            "#!/bin/sh\nprintf '%s' \"$1\" > \"$OPENED_URL_FILE\"\n",
            encoding="utf-8",
        )
        opener.chmod(0o755)

        environment = dict(os.environ)
        environment["PATH"] = f"{bin_dir}{os.pathsep}{environment.get('PATH', '')}"
        environment["SKY_GITLAB_GROUP_PATH"] = "sky_airline"
        environment["GLAB_RESPONSE_FILE"] = str(response)
        environment["OPENED_URL_FILE"] = str(root / "opened-url")
        return environment

    def run_script(
        self, environment: dict[str, str], *arguments: str
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(SCRIPT), *arguments],
            env=environment,
            check=False,
            capture_output=True,
            text=True,
        )

    def test_applies_positive_result_limit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            projects = [
                {
                    "id": index,
                    "name": f"repo-{index}",
                    "path_with_namespace": f"sky_airline/repo-{index}",
                    "ssh_url_to_repo": f"git@example/repo-{index}.git",
                    "web_url": f"https://gitlab.example/repo-{index}",
                }
                for index in range(3)
            ]
            result = self.run_script(self.environment(root, projects), "repo", "path", "2")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                result.stdout.splitlines(),
                ["sky_airline/repo-0", "sky_airline/repo-1"],
            )

    def test_open_requires_one_confirmed_match(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            projects = [
                {
                    "id": 1,
                    "name": "repo-a",
                    "path_with_namespace": "sky_airline/repo-a",
                    "ssh_url_to_repo": "git@example/repo-a.git",
                    "web_url": "https://gitlab.example/repo-a",
                },
                {
                    "id": 2,
                    "name": "repo-b",
                    "path_with_namespace": "sky_airline/repo-b",
                    "ssh_url_to_repo": "git@example/repo-b.git",
                    "web_url": "https://gitlab.example/repo-b",
                },
            ]
            environment = self.environment(root, projects)
            result = self.run_script(environment, "repo", "open")

            self.assertEqual(result.returncode, 4)
            self.assertIn("select one exact project path", result.stderr)
            self.assertFalse(Path(environment["OPENED_URL_FILE"]).exists())

    def test_open_uses_confirmed_web_url(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            projects = [
                {
                    "id": 1,
                    "name": "repo-a",
                    "path_with_namespace": "sky_airline/repo-a",
                    "ssh_url_to_repo": "git@example/repo-a.git",
                    "web_url": "https://gitlab.example/repo-a",
                }
            ]
            environment = self.environment(root, projects)
            result = self.run_script(environment, "repo-a", "open")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                Path(environment["OPENED_URL_FILE"]).read_text(encoding="utf-8"),
                "https://gitlab.example/repo-a",
            )


if __name__ == "__main__":
    unittest.main()
