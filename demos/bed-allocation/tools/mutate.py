#!/usr/bin/env python3
"""Compile independent hand mutants and require each to differ from the original."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MUTANTS = [
    ('same-bed-weight', 'plan.sameBed += 1000 * same', 'plan.sameBed += 100 * same'),
    ('same-bed-unassigned', 'a.placed && b.placed && a.bed == b.bed', 'a.bed == b.bed'),
    ('same-night-clamp', 'int same = max(0, (to - from) / 1 day + 1);', 'int same = (to - from) / 1 day + 1;'),
    ('same-night-inclusive', 'int same = max(0, (to - from) / 1 day + 1);', 'int same = max(0, (to - from) / 1 day);'),
    ('overlap-start', 'Date from = a.arrival > b.arrival ? a.arrival : b.arrival;', 'Date from = a.arrival < b.arrival ? a.arrival : b.arrival;'),
    ('overlap-end', 'Date to = a.departure < b.departure ? a.departure : b.departure;', 'Date to = a.departure > b.departure ? a.departure : b.departure;'),
    ('mixed-room-same-room', '&& a.room == b.room\n', '\n'),
    ('mixed-room-same-gender', '\n                    && a.gender != b.gender)', '\n                    && true)'),
    ('mixed-room-weight', 'plan.differentGender += 1000 * same', 'plan.differentGender += 500 * same'),
    ('female-room-weight', 'Limit.MALE_ONLY ? 50 * s.nights', 'Limit.MALE_ONLY ? 40 * s.nights'),
    ('female-room-limit', 's.gender == Gender.FEMALE && s.limit == Limit.MALE_ONLY', 's.gender == Gender.FEMALE && s.limit == Limit.FEMALE_ONLY'),
    ('male-room-limit', 's.gender == Gender.MALE && s.limit == Limit.FEMALE_ONLY ? 50', 's.gender == Gender.MALE && s.limit == Limit.MALE_ONLY ? 50'),
    ('minimum-age-strict', 'd.hasMin && d.minAge > s.age', 'd.hasMin && d.minAge >= s.age'),
    ('maximum-age-strict', 'd.hasMax && d.maxAge < s.age', 'd.hasMax && d.maxAge <= s.age'),
    ('maximum-age-unbounded', 'd.hasMax && d.maxAge < s.age', 'd.maxAge < s.age'),
    ('required-weight', '50 * s.nights * s.missingRequired', '50 * s.missingRequired'),
    ('required-all-needs', 's.missingRequired += n.required ? 1 : 0;', 's.missingRequired += 1;'),
    ('preferred-all-needs', 's.missingPreferred += n.required ? 0 : 1;', 's.missingPreferred += 1;'),
    ('need-of-other-stay', 'n.stay == s.code && !plan.fittings', '!plan.fittings'),
    ('fitting-of-other-room', 'plan.fittings[room == s.room && name == n.name]', 'plan.fittings[name == n.name]'),
    ('preferred-equipment-weight', 'plan.preferredEquipment += 50 * s.nights * s.missingPreferred', 'plan.preferredEquipment += 10 * s.nights * s.missingPreferred'),
    ('capacity-strict', 's.preferredCapacity < s.capacity', 's.preferredCapacity <= s.capacity'),
    ('capacity-unset', 's.hasPreferred && s.preferredCapacity < s.capacity', 's.preferredCapacity < s.capacity'),
    ('specialty-weight', 'plan.specialty += skill == null ? 10', 'plan.specialty += skill == null ? 8'),
    ('specialty-other-department', 'plan.skills[dept == s.dept && name == s.specialty]', 'plan.skills[name == s.specialty]'),
    ('priority-from-zero', 'skill.priority > 1 ? 10 * (skill.priority - 1)', 'skill.priority > 1 ? 10 * skill.priority'),
    ('unassigned-count', 'plan.unassigned += s.nights;', 'plan.unassigned += 1;'),
    ('nights-exclusive', '(s.departure - s.arrival) / 1 day + 1;', '(s.departure - s.arrival) / 1 day;'),
    ('medium-total', 'plan.medium = plan.unassigned;', 'plan.medium = 0;'),
    ('soft-total', '+ plan.specialtyPriority + plan.preferredEquipment;', '+ plan.specialtyPriority;'),
    ('hard-total', '\n        + plan.maximumAge + plan.requiredEquipment;', '\n        + plan.requiredEquipment;'),
    ('placed-flag', 's.placed = s.bed != null;', 's.placed = s.bed == null;'),
]


def main():
    source = ROOT / "spp"
    original = (source / "bedplan.spp").read_text()
    for name, before, after in MUTANTS:
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        if original.count(before) != 1:
            raise RuntimeError(f"{name}: mutation point is missing or ambiguous")
        scratch = ROOT / ".scratch" / "mutants" / name
        candidate = scratch / "source"
        candidate.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / "bedplan.app", candidate / "bedplan.app")
        (candidate / "bedplan.spp").write_text(original.replace(before, after))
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
