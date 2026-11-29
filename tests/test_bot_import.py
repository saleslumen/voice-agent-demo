"""bot.py must not require runtime config at import."""

import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BotImportTest(unittest.TestCase):
    def test_import_without_required_api_keys(self):
        env = {key: "" for key in os.environ}
        env["PYTHONPATH"] = str(ROOT)
        env["DEEPGRAM_API_KEY"] = ""
        env["SALESLUMEN_API_KEY"] = ""
        env["SALESLUMEN_ORGANIZATION_ID"] = ""
        code = 'import os; os.chdir(r"%s"); import bot' % ROOT
        completed = subprocess.run(
            [sys.executable, "-c", code],
            env=env,
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr or completed.stdout)


if __name__ == "__main__":
    unittest.main()