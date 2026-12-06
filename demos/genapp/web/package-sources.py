#!/usr/bin/env python3
"""Package the pinned IBM GENAPP COBOL and compute the conversion summary.

Usage: package-sources.py UPSTREAM_CHECKOUT PIN OUT_DIR GENAPP_DIR

Reads the 31 COBOL programs and the upstream LICENSE from Git objects at PIN, writes them to
OUT_DIR/cobol/, and writes OUT_DIR/summary.json with COBOL and S++ line counts per program.
"""
import json
from pathlib import Path
import re
import subprocess
import sys


def git(checkout, *args):
    return subprocess.check_output(["git", "-C", checkout, *args])


def spp_counts(text):
    """Split S++ lines into business logic (scenarios, calculations), definitions, comments and blank."""
    counts = dict(business=0, definitions=0, comments=0, blank=0)
    kind = None
    depth = 0
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            counts["blank"] += 1
            continue
        if stripped.startswith("//"):
            counts["comments"] += 1
            continue
        if depth == 0 and kind is None:
            kind = "business" if re.match(r"(readonly\s+)?(Scenario|atomic|calculate|query)\b", stripped) else "definitions"
        counts[kind] += 1
        depth += stripped.count("{") - stripped.count("}")
        if depth <= 0:
            depth = 0
            kind = None
    return counts


def main():
    checkout, pin, out, genapp = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
    names = sorted(n for n in git(checkout, "ls-tree", "-r", "--name-only", pin).decode().split()
                   if re.fullmatch(r"base/src/lg[a-z0-9]+\.cbl", n))
    cobol = out / "cobol"
    cobol.mkdir(parents=True, exist_ok=True)
    (cobol / "LICENSE").write_bytes(git(checkout, "show", f"{pin}:LICENSE"))
    programs = {}
    for name in names:
        program = Path(name).stem.upper()
        data = git(checkout, "show", f"{pin}:{name}")
        (cobol / f"{program}.cbl").write_bytes(data)
        programs[program] = dict(cobolLines=len(data.decode("latin-1").splitlines()))
    totals = dict(cobolLines=0, spp=0, business=0, definitions=0, comments=0, blank=0)
    for program, entry in sorted(programs.items()):
        text = (genapp / "spp" / f"{program}.spp").read_text()
        entry["spp"] = len(text.splitlines())
        entry.update(spp_counts(text))
        for key in totals:
            totals[key] += entry["cobolLines" if key == "cobolLines" else key]
    shared = {}
    for name in ("entry", "store"):
        text = (genapp / "spp" / f"{name}.spp").read_text()
        shared[name] = dict(spp=len(text.splitlines()), **spp_counts(text))
    app = len((genapp / "spp" / "genapp.app").read_text().splitlines())
    resources = {}
    for path in sorted((genapp / "app").rglob("*")):
        if path.is_file():
            resources[str(path.relative_to(genapp / "app"))] = len(path.read_text().splitlines())
    adapters = sum(len(p.read_text().splitlines()) for p in (genapp / "runner").glob("*.java") if p.name != "DemoBridge.java")
    summary = dict(pin=pin, programs=programs, totals=totals, shared=shared, appLines=app, resources=resources,
                   adapterLines=adapters)
    (out / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True))
    print(f"packaged {len(programs)} programs, {totals['cobolLines']} COBOL lines, {totals['spp']} S++ lines")


main()
