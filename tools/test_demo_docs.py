"""Regression checks for the published demo instructions."""
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
DEMOS = ROOT / "demos"
EXCHANGE = DEMOS / "opex-exchange"


def readme(name):
    return (DEMOS / name / "README.md").read_text()


class DemoInstructions(unittest.TestCase):
    def test_exchange_startup(self):
        docs = readme("opex-exchange")
        starts = [block for block in re.findall(r"```bash\n(.*?)```", docs, re.S)
                  if "out/exchange/start.sh" in block]
        self.assertEqual(len(starts), 1)
        commands = starts[0].replace("\\\n", "")
        subprocess.run(["bash", "-n"], input=commands, text=True, check=True)
        self.assertRegex(commands, r'WEBAPP_DIST=.*out/webapp.*web/build-demo.sh')
        self.assertLess(commands.index("web/build-webapp.sh"), commands.index("web/build-demo.sh"))
        self.assertLess(commands.index("web/build-demo.sh"), commands.index("out/exchange/start.sh"))

    def test_exchange_restart(self):
        guide = (EXCHANGE / "web/guide/index.html").read_text().split('id="crash"')[1].split("</article>")[0]
        for page in (readme("opex-exchange"), guide):
            self.assertIn("DATA_DIR", page)
            self.assertIn("archive", page)
            self.assertNotIn("survive a restart", page)
            self.assertNotIn("order ids are identical", page)
        self.assertNotIn("private market", readme("opex-exchange"))

    def test_genapp_policy_actions(self):
        from website import site_pages

        section = site_pages.demos().split('id="genapp"')[1].split("</section>")[0]
        self.assertNotIn("update and delete motor, endowment, house and commercial", section)
        self.assertIn("Commercial policies", section)
        self.assertIn("no update", section)

    def test_formance_replays_both_session_sets(self):
        run = readme("formance").split("## Running it")[1]
        self.assertNotIn("only with the earlier CLI", run)
        self.assertIn("tools/run-sessions.sh sessions-b", run)
        self.assertLess(run.index("tools/build-oracle.sh"), run.index("tools/run-sessions.sh"))
        self.assertIn("tools/run-quantum.sh grid", run)

    def test_eshop_distinguishes_classified_differences(self):
        doc = readme("eshop")
        for section in (doc.split("<!-- facts:end")[0], doc.split("## Results")[1].split("## How")[0]):
            self.assertIn("210 steps", section)
            self.assertIn("0 unexplained differences", section)

    def test_oracle_shell_examples(self):
        for name in ("tariff-core", "py3dbp-packing", "quantlib-bonds",
                     "bed-allocation", "flight-crew-scheduling", "school-timetabling"):
            with self.subTest(name=name):
                run = readme(name).split("## Run\n")[1]
                commands = "\n".join(line for line in run.splitlines() if line.startswith("    "))
                self.assertIn("export BASIC_CLI_JAR=", commands)
                result = subprocess.run(["bash", "-n"], input=commands, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
