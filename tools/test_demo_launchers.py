"""Check demo launcherss with local stand-ins for the JDK launcher."""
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

    def test_exchange_browser_settings(self):
        # Stop at the first navigation, before any network or browser activity.
        probe = """
const fs = require('node:fs');
const vm = require('node:vm');
const page = {setViewport() {}, on() {}, goto(url) { console.log(url); process.exit(0); }};
const puppeteer = {launch(options) {
    console.log(options.executablePath);
    return {newPage() { return page; }};
}};
vm.runInNewContext(fs.readFileSync(process.argv[1], 'utf8'), {
    process, require(name) { console.log(name); return puppeteer; }
});
"""
        for script, path in [("e2e-final.js", "/login"), ("e2e-guide.js", "/")]:
            with self.subTest(script=script):
                result = subprocess.check_output(
                    ["node", "-e", probe, DEMOS / "opex-exchange/web/e2e" / script],
                    env={**os.environ, "PUPPETEER_CORE": "test-module", "CHROME": "test-browser"},
                    text=True)
                self.assertEqual(result.splitlines(), [
                    "test-module", "test-browser", "http://127.0.0.1:18102/demo/exchange" + path])
