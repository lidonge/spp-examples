#!/usr/bin/env python3
"""Compile independent hand mutants and require each to differ from the original."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MUTANTS = [
    ('skill-inverted', 'a.skill in s.skills ? 0 : 1', 'a.skill in s.skills ? 1 : 0'),
    ('skill-ignored', 'roster.missingSkill += a.skill in s.skills ? 0 : 1;', 'roster.missingSkill += 0;'),
    ('skill-weight', '100 * roster.missingSkill', '10 * roster.missingSkill'),
    ('staff-lookup', 'roster.staff[code == a.staff].first', 'roster.staff[0]'),
    ('overlap-all-ordered-pairs', 'code > a.code && staff == a.staff && dep < a.arr', 'code != a.code && staff == a.staff && dep < a.arr'),
    ('overlap-self-pair', 'code > a.code && staff == a.staff && dep < a.arr', 'staff == a.staff && dep < a.arr'),
    ('overlap-other-staff', 'staff == a.staff && dep < a.arr && a.dep < arr', 'dep < a.arr && a.dep < arr'),
    ('overlap-touching', 'dep < a.arr && a.dep < arr', 'dep <= a.arr && a.dep <= arr'),
    ('overlap-one-sided', 'dep < a.arr && a.dep < arr', 'dep < a.arr'),
    ('overlap-weight', '10 * roster.overlap', '5 * roster.overlap'),
    ('unavailable-departure-day-only', 'day in [a.depDay, a.arrDay]', 'day == a.depDay'),
    ('unavailable-arrival-day-excluded', 'day in [a.depDay, a.arrDay]', 'day in [a.depDay, a.arrDay - 1 day]'),
    ('unavailable-other-staff', 'staff == a.staff && day in', 'day in'),
    ('unavailable-weight', '10 * roster.unavailable', '5 * roster.unavailable'),
    ('first-leg-latest', 'dep < a.dep].exists', 'dep > a.dep].exists'),
    ('first-leg-tie-free', 'dep < a.dep].exists', 'dep <= a.dep].exists'),
    ('first-leg-destination', 's.home != a.origin', 's.home != a.destination'),
    ('last-leg-tie-free', 'dep > a.dep].exists', 'dep >= a.dep].exists'),
    ('last-leg-origin', 's.home != a.destination', 's.home != a.origin'),
    ('last-leg-dropped', '(roster.awayStart + roster.awayEnd)', '(roster.awayStart)'),
    ('away-weight', '1000 * (roster.awayStart', '500 * (roster.awayStart'),
    ('transfer-not-consecutive', '&& !roster.legs[staff == a.staff && code != a.code && dep >= a.dep && dep < n.dep].exists', ''),
    ('transfer-between-start-strict', 'dep >= a.dep && dep < n.dep', 'dep > a.dep && dep < n.dep'),
    ('transfer-between-end-inclusive', 'dep >= a.dep && dep < n.dep', 'dep >= a.dep && dep <= n.dep'),
    ('transfer-between-counts-self', 'code != a.code && dep >= a.dep', 'dep >= a.dep'),
    ('transfer-between-other-staff', 'roster.legs[staff == a.staff && code != a.code', 'roster.legs[code != a.code'),
    ('transfer-same-airport', 'a.destination != n.origin', 'a.destination == n.origin'),
    ('transfer-wrong-airport', 'a.destination != n.origin', 'a.origin != n.origin'),
    ('transfer-same-departure', 'n.dep > a.dep', 'n.dep >= a.dep'),
    ('transfer-other-staff', 'n.staff == a.staff && n.dep > a.dep', 'n.dep > a.dep'),
    ('hard-without-transfer', '+ roster.transfer +', '+'),
]


def main():
    source = ROOT / "spp"
    original = (source / "crew.spp").read_text()
    for name, before, after in MUTANTS:
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        pattern = re.compile(r"\s*".join(re.escape(token) for token in before.split()))
        if len(pattern.findall(original)) != 1:
            raise RuntimeError(f"{name}: mutation point is missing or ambiguous")
        scratch = ROOT / ".scratch" / "mutants" / name
        candidate = scratch / "source"
        candidate.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / "crew.app", candidate / "crew.app")
        (candidate / "crew.spp").write_text(pattern.sub(lambda _: after, original))
        build = scratch / "build"
        subprocess.run([ROOT / "tools/build-spp.sh", candidate, build], cwd=ROOT, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        outcome = subprocess.run([ROOT / "tools/difftest.py", "--build", build],
                                 cwd=ROOT, capture_output=True, text=True)
        if outcome.returncode == 2 and ("did not terminate" in outcome.stdout or "S++ crashed" in outcome.stdout):
            print(f"{name}: caught ({'does not terminate' if 'terminate' in outcome.stdout else 'crashes'})", flush=True)
            continue
        summary = re.search(r"\b([1-9]\d*) differences", outcome.stdout)
        if outcome.returncode != 1 or summary is None:
            print(f"{name}: SURVIVED", flush=True)
            continue
        print(f"{name}: caught ({summary.group(1)} field differences)", flush=True)
    print(f"{len(MUTANTS)} mutants checked")


if __name__ == "__main__":
    main()
