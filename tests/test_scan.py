"""Automated tests for scripts/scan.py using temporary fixture repositories."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCANNER = ROOT / "scripts" / "scan.py"


class TestDeadCodeCleanerScanner(unittest.TestCase):
    def run_scanner(self, target: Path) -> dict:
        proc = subprocess.run(
            [sys.executable, str(SCANNER), str(target), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        return json.loads(proc.stdout)

    def test_detects_secret_and_masks_value(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "config.py").write_text('AWS_KEY = "AKIAIOSFODNN7EXAMPLE"\n', encoding="utf-8")
            report = self.run_scanner(repo)
            items = [f["item"] for f in report["findings"]]
            self.assertTrue(any("AWS Access Key" in item for item in items))
            self.assertFalse(any("AKIAIOSFODNN7EXAMPLE" in item for item in items), "Secret must be masked")

    def test_detects_browser_localstorage_token(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "auth.js").write_text('localStorage.setItem("token", userToken);\n', encoding="utf-8")
            report = self.run_scanner(repo)
            self.assertTrue(
                any(f["category"] == "security" and f["severity"] == "medium" for f in report["findings"])
            )

    def test_clean_repo_returns_zero_findings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "app").mkdir()
            (repo / "app" / "page.tsx").write_text("export default function Page() { return null; }\n", encoding="utf-8")
            report = self.run_scanner(repo)
            self.assertEqual(report["total_findings"], 0)
            self.assertIn("checks_failed", report)

    def test_fail_on_findings_returns_exit_code_one(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "env.js").write_text('const gKey = "AIzaSyD1234567890abcdef1234567890abcdef12";\n', encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(SCANNER), str(repo), "--json", "--fail-on-findings"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 1)
            report = json.loads(proc.stdout)
            self.assertTrue(any("Google API Key" in f["item"] for f in report["findings"]))

    def test_detects_env_json_password_and_sk_proj_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / ".env").write_text("API_KEY=supersecretvalue99\n", encoding="utf-8")
            (repo / "config.json").write_text('{"password": "mysecret123"}\n', encoding="utf-8")
            (repo / "ai.py").write_text('OPENAI_KEY = "sk-proj-abc1234567890xyz987654"\n', encoding="utf-8")
            report = self.run_scanner(repo)
            locations = {f["location"].split(":")[0] for f in report["findings"]}
            self.assertIn(".env", locations)
            self.assertIn("config.json", locations)
            self.assertIn("ai.py", locations)

    def test_ignores_safe_unquoted_password_and_secret_references(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "app.js").write_text(
                'password = request.form["password"]\n'
                "const secret = process.env.SECRET;\n"
                "password: hashedPassword,\n"
                "password = get_password()\n",
                encoding="utf-8",
            )
            report = self.run_scanner(repo)
            self.assertEqual(report["total_findings"], 0)


if __name__ == "__main__":
    unittest.main()
