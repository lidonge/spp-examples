#!/usr/bin/env python3
"""Replay the GENAPP difftest cases on the S++ candidate and record every scenario call.

Run from a scratch copy of the translation work tree (tools/, runner/, spp/, oracle/).
`hook` patches only that copy's runner so each scenario call is printed. `capture`
replays the cases, requires the candidate observation of every case to equal the
archived `spp` fingerprint in the evidence report, and writes one JSON per program.
"""
import argparse
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
os.environ.setdefault("GENAPP_WORK", str(ROOT / ".work/genapp-feat-pilot"))
import difftest  # noqa: E402

LIFECYCLES = {"motor-lifecycle": "motor", "endowment-lifecycle": "endowment",
              "house-lifecycle": "house", "commercial-lifecycle": "commercial"}
PROGRAMS = ("LGACUS01", "LGAPOL01", "LGASTAT1", "LGDPOL01", "LGICUS01", "LGICVS01", "LGIPOL01",
            "LGIPVS01", "LGSETUP", "LGSTSQ", "LGTESTC1", "LGTESTP1", "LGTESTP2", "LGTESTP3",
            "LGTESTP4", "LGUCDB01", "LGUCUS01", "LGUCVS01", "LGUPOL01", "LGWEBST5")


def hook():
    scenario = ROOT / "runner/ScenarioRunner.java"
    text = scenario.read_text()
    old = "        return mapper.valueToTree(request);\n    }\n\n    public static void main"
    new = ('        var response = mapper.valueToTree(request);\n'
           '        var call = mapper.createObjectNode();\n'
           '        call.put("scenario", scenario);\n'
           '        call.set("request", before);\n'
           '        call.set("response", response);\n'
           '        System.out.println("@CALL " + mapper.writeValueAsString(call));\n'
           '        return response;\n    }\n\n    public static void main')
    if old not in text:
        raise SystemExit("ScenarioRunner.java has an unexpected shape")
    text = text.replace("        runtime.executeGeneratedService", "        var before = facts.deepCopy();\n        runtime.executeGeneratedService", 1)
    scenario.write_text(text.replace(old, new))
    fixture = ROOT / "runner/PilotFixture.java"
    text = fixture.read_text()
    old = "                            replies.add(image);\n"
    if old not in text:
        raise SystemExit("PilotFixture.java has an unexpected shape")
    fixture.write_text(text.replace(old, old + '                            System.out.println("@STEP");\n', 1))


def replay(fixtures):
    """Run the candidate once for all fixtures and split the call stream per case."""
    import subprocess
    classpath = (difftest.WORK / "spp-generated" / "classpath").read_text().strip()
    data = "".join(json.dumps(case, separators=(",", ":")) + "\n" for case in fixtures)
    proc = subprocess.run([difftest.JAVA, f"-Djava.io.tmpdir={difftest.WORK}", "-cp", classpath,
                           "pilot.spp.CandidateRunner"], cwd=ROOT, input=data, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
    if proc.returncode != 0:
        raise RuntimeError("candidate failed:\n" + proc.stdout[-2000:])
    results, cases, current, steps = [], [], [], []
    for line in proc.stdout.splitlines():
        if line.startswith("@CALL "):
            current.append(json.loads(line[6:]))
        elif line == "@STEP":
            steps.append(current)
            current = []
        elif line.startswith("@RESULT "):
            results.append(json.loads(line[8:]))
            cases.append(steps if steps else current)
            current, steps = [], []
    if len(results) != len(fixtures):
        raise RuntimeError(f"{len(results)} results for {len(fixtures)} cases")
    return results, cases


def gate(program, fixtures, results, archived):
    """Candidate observation must equal the archived S++ fingerprint of the same case."""
    by_name = {row["case"]: row for row in archived}
    if [fixture["case"] for fixture in fixtures] != [row["case"] for row in archived]:
        raise ValueError(f"{program}: case inventory differs from the archived report")
    for fixture, result in zip(fixtures, results, strict=True):
        observed = difftest.describe(fixture, result, result)
        expected = by_name[fixture["case"]]
        if observed["differences"] or expected["differences"]:
            raise ValueError(f"{program}/{fixture['case']}: unresolved differences {observed['differences']}")
        if observed["spp"] != expected["spp"] or observed["facts"] != expected["facts"]:
            raise ValueError(f"{program}/{fixture['case']}: candidate fingerprint differs from the archive")


def capture(evidence, name, output):
    archived = json.loads((evidence / f"{name}-difftest.json").read_text() if name in PROGRAMS
                          else (evidence / f"{name}.json").read_text())
    if name in LIFECYCLES:
        product = LIFECYCLES[name]
        lifecycle = {"motor": difftest.lifecycle_case, "commercial": difftest.commercial_lifecycle}
        fixture = lifecycle[product]() if product in lifecycle else difftest.menu_lifecycle(product)
        results, calls = replay([fixture])
        reports = difftest.describe_lifecycle(fixture, results[0], results[0])
        if len(reports) != len(archived):
            raise ValueError(f"{name}: step count differs")
        for report, expected in zip(reports, archived, strict=True):
            if report["differences"] or expected["differences"] or report["spp"] != expected["spp"] \
                    or report["facts"] != expected["facts"]:
                raise ValueError(f"{name}/{expected['case']}: candidate fingerprint differs from the archive")
        rows = [{"case": step["case"], "calls": step_calls}
                for step, step_calls in zip(fixture["steps"], calls[0], strict=True)]
    else:
        fixtures = list(difftest.cases(name))
        results, calls = replay(fixtures)
        gate(name, fixtures, results, archived)
        rows = [{"case": fixture["case"], "calls": case_calls} for fixture, case_calls in zip(fixtures, calls, strict=True)]
    (output / f"{name}.json").write_text(json.dumps(rows, separators=(",", ":")) + "\n")
    print(f"{name}: {len(rows)} cases, {sum(len(row['calls']) for row in rows)} calls, fingerprints match", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("hook")
    run = commands.add_parser("capture")
    run.add_argument("evidence", type=Path)
    run.add_argument("output", type=Path)
    run.add_argument("names", nargs="*")
    args = parser.parse_args()
    if args.command == "hook":
        hook()
        return
    args.output.mkdir(parents=True, exist_ok=True)
    for name in args.names or (*PROGRAMS, *LIFECYCLES):
        capture(args.evidence, name, args.output)


if __name__ == "__main__":
    main()
