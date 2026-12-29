"""Check demo launchers with local stand-ins for the JDK launcher."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

DEMOS = Path(__file__).resolve().parents[1] / "demos"


class DemoLaunchers(unittest.TestCase):
    def test_medusa_uses_configured_jdk(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            java = root / "test jdk" / "bin" / "java"
            java.parent.mkdir(parents=True)
            java.write_text("""#!/bin/sh
echo '@RESULT {"value":42}'
""")
            java.chmod(0o755)
            (root / "cases").write_text('{"id":1,"scenario":"example","request":{}}')
            (root / "expected").write_text('{"id":1,"expect":{"value":42}}')
            (root / "classpath").write_text(".")
            result = subprocess.run(
                [sys.executable, DEMOS / "medusa/tools/difftest.py",
                 "--cases", "cases", "--expected", "expected", "--classpath", "classpath"],
                cwd=root, env={**os.environ, "HOME": tmp, "JAVA_HOME": str(java.parents[1])},
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
