#!/usr/bin/env python3
"""Compile independent hand mutants and require each to differ from the original."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MUTANTS = [
    ("overspeed-strict", "overspeed", "r.speed > overspeed.limit * overspeed.multiplier", "r.speed >= overspeed.limit * overspeed.multiplier"),
    ("overspeed-no-multiplier", "overspeed", "r.speed > overspeed.limit * overspeed.multiplier", "r.speed > overspeed.limit"),
    ("overspeed-duration-strict", "overspeed", "r.fixTime - overspeed.since >= overspeed.minimalDuration", "r.fixTime - overspeed.since > overspeed.minimalDuration"),
    ("overspeed-refire", "overspeed", "overspeed.over && overspeed.timed && r.fixTime", "overspeed.over && r.fixTime"),
    ("overspeed-keeps-geofence", "overspeed", "overspeed.timed = false;\n            overspeed.fenceId = 0;\n        }\n        overspeed.cursor", "overspeed.timed = false;\n        }\n        overspeed.cursor"),
    ("overspeed-since-device-time", "overspeed", "overspeed.since = r.fixTime;", "overspeed.since = r.deviceTime;"),
    ("overspeed-forgets-geofence", "overspeed", "overspeed.fenceId = overspeed.geofenceId;", "overspeed.fenceId = 0;"),
    ("overspeed-event-fix-time", "overspeed", "time: r.deviceTime, speed: r.speed", "time: r.fixTime, speed: r.speed"),
    ("overspeed-no-limit", "overspeed", "if (overspeed.limit == 0 ||", "if (overspeed.limit < 0 ||"),
    ("overspeed-reports-threshold", "overspeed", "limit: overspeed.limit, geofenceId", "limit: overspeed.limit * overspeed.multiplier, geofenceId"),
    ("overspeed-position", "overspeed", "positionId: r.id,\n                time: r.deviceTime", "positionId: overspeed.cursor,\n                time: r.deviceTime"),
    ("overspeed-recover", "overspeed", "overspeed.over && !above", "overspeed.over && above"),
    ("overspeed-start-while-over", "overspeed", "above && !overspeed.over", "above"),
    ("motion-keeps-distance", "motion", "motion.timed = false;\n    motion.distance = 0;\n}", "motion.timed = false;\n}"),
    ("motion-signal-keeps-timer", "motion", "motion.moving = false;\n        clearPeriod;", "motion.moving = false;"),
    ("motion-signal-strict", "motion", ">= motion.noDataDuration", "> motion.noDataDuration"),
    ("motion-signal-any-streak", "motion", "motion.hasLast && motion.streak && ", "motion.hasLast && "),
    ("motion-trip-duration-strict", "motion", "elapsed >= motion.tripDuration", "elapsed > motion.tripDuration"),
    ("motion-trip-distance-strict", "motion", "reading.distance - motion.distance >= motion.tripDistance", "reading.distance - motion.distance > motion.tripDistance"),
    ("motion-parking-strict", "motion", "elapsed >= motion.parkingDuration", "elapsed > motion.parkingDuration"),
    ("motion-ignition-ignores-switch", "motion", "(motion.useIgnition && reading.ignition == Ignition.OFF)", "reading.ignition == Ignition.OFF"),
    ("motion-ignition-unknown", "motion", "reading.ignition == Ignition.OFF)", "reading.ignition != Ignition.ON)"),
    ("motion-event-time", "motion", "positionId: motion.positionId, time: motion.since}", "positionId: motion.positionId, time: motion.lastDevice}"),
    ("motion-streak-flip", "motion", "if (motion.streak == reading.motion) {", "if (motion.streak != reading.motion) {"),
    ("motion-streak-after-event", "motion", "motion.streak = reading.motion;", "motion.streak = true;"),
    ("motion-since-device-time", "motion", "motion.since = reading.fixTime;", "motion.since = reading.deviceTime;"),
    ("motion-distance-baseline", "motion", "motion.distance = reading.distance;", "motion.distance = 0;"),
    ("motion-signal-event-time", "motion", "positionId: motion.lastId, time: motion.lastDevice}", "positionId: motion.lastId, time: motion.lastFix}"),
    ("motion-position-id", "motion", "motion.positionId = reading.id;", "motion.positionId = motion.lastId;"),
    ("motion-last-device-time", "motion", "motion.lastDevice = reading.deviceTime;", "motion.lastDevice = reading.fixTime;"),
    ("motion-event-kind", "motion", "kind: reading.motion ? Kind.MOVING : Kind.STOPPED", "kind: Kind.MOVING"),
]


def main():
    source = ROOT / "spp"
    original = (source / "fleet.spp").read_text()
    for name, unit, before, after in MUTANTS:
        if original.count(before) != 1:
            raise RuntimeError(f"{name}: mutation point is missing or ambiguous")
        scratch = ROOT / ".scratch" / "mutants" / name
        candidate = scratch / "source"
        candidate.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / "fleet.app", candidate / "fleet.app")
        (candidate / "fleet.spp").write_text(original.replace(before, after))
        build = scratch / "build"
        subprocess.run([ROOT / "tools/build-spp.sh", candidate, build], cwd=ROOT, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        outcome = subprocess.run([ROOT / "tools/difftest.py", unit, "--build", build],
                                 cwd=ROOT, capture_output=True, text=True)
        if outcome.returncode == 2 and ("did not terminate" in outcome.stdout or "S++ crashed" in outcome.stdout):
            print(f"{name}: caught ({'does not terminate' if 'terminate' in outcome.stdout else 'crashes'})", flush=True)
            continue
        summary = re.search(r"\b([1-9]\d*) differences", outcome.stdout)
        if outcome.returncode != 1 or summary is None:
            print(outcome.stdout, outcome.stderr[-500:], file=sys.stderr)
            raise RuntimeError(f"{name}: expected field differences from a compiled mutant")
        print(f"{name}: caught ({summary.group(1)} field differences)", flush=True)
    print(f"{len(MUTANTS)} mutants, all caught")


if __name__ == "__main__":
    main()
