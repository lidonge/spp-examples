#!/usr/bin/env python3
"""Compile independent hand mutants and require each to differ from the original."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MUTANTS = [
    ('room-no-slot', 'slot == l.slot && room == l.room', 'room == l.room'),
    ('room-no-room', 'slot == l.slot && room == l.room', 'slot == l.slot'),
    ('room-all-ordered-pairs', 'plan.roomConflict += plan.lessons[code > l.code && ', 'plan.roomConflict += plan.lessons[code != l.code && '),
    ('room-self-pair', 'plan.roomConflict += plan.lessons[code > l.code && ', 'plan.roomConflict += plan.lessons['),
    ('room-pair-reversed', 'plan.roomConflict += plan.lessons[code > l.code', 'plan.roomConflict += plan.lessons[code >= l.code'),
    ('teacher-no-slot', 'slot == l.slot && teacher == l.teacher', 'teacher == l.teacher'),
    ('teacher-conflict-by-group', 'slot == l.slot && teacher == l.teacher', 'slot == l.slot && group == l.group'),
    ('group-no-slot', 'slot == l.slot && group == l.group', 'group == l.group'),
    ('group-conflict-by-subject', 'slot == l.slot && group == l.group', 'slot == l.slot && subject == l.subject'),
    ('stability-same-room', 'teacher == l.teacher && room != l.room', 'teacher == l.teacher && room == l.room'),
    ('stability-by-group', 'teacher == l.teacher && room != l.room', 'group == l.group && room != l.room'),
    ('stability-all-ordered-pairs', 'plan.teacherRoomStability += plan.lessons[code > l.code', 'plan.teacherRoomStability += plan.lessons[code != l.code'),
    ('efficiency-no-day', 'teacher == l.teacher && day == l.day && start >= l.end', 'teacher == l.teacher && start >= l.end'),
    ('efficiency-by-group', 'teacher == l.teacher && day == l.day && start >= l.end', 'group == l.group && day == l.day && start >= l.end'),
    ('efficiency-start-strict', 'teacher == l.teacher && day == l.day && start >= l.end', 'teacher == l.teacher && day == l.day && start > l.end'),
    ('efficiency-break-strict', 'start <= l.end + MAX_BREAK].length; plan.studentGroupSubjectVariety', 'start < l.end + MAX_BREAK].length; plan.studentGroupSubjectVariety'),
    ('efficiency-skips-self', 'plan.teacherTimeEfficiency += plan.lessons[teacher', 'plan.teacherTimeEfficiency += plan.lessons[code != l.code && teacher'),
    ('variety-no-day', 'group == l.group && day == l.day && start >= l.end', 'group == l.group && start >= l.end'),
    ('variety-no-subject', 'subject == l.subject && group == l.group', 'group == l.group'),
    ('variety-no-group', 'subject == l.subject && group == l.group', 'subject == l.subject'),
    ('variety-start-strict', 'group == l.group && day == l.day && start >= l.end', 'group == l.group && day == l.day && start > l.end'),
    ('variety-break-strict', 'start <= l.end + MAX_BREAK].length; } plan.hard', 'start < l.end + MAX_BREAK].length; } plan.hard'),
    ('max-break-29', 'const int MAX_BREAK = 30;', 'const int MAX_BREAK = 29;'),
    ('max-break-31', 'const int MAX_BREAK = 30;', 'const int MAX_BREAK = 31;'),
    ('hard-without-group', 'plan.roomConflict + plan.teacherConflict + plan.studentGroupConflict;', 'plan.roomConflict + plan.teacherConflict;'),
    ('hard-without-teacher', 'plan.roomConflict + plan.teacherConflict + plan.studentGroupConflict;', 'plan.roomConflict + plan.studentGroupConflict;'),
    ('soft-efficiency-penalised', 'plan.teacherTimeEfficiency - plan.teacherRoomStability', 'plan.teacherTimeEfficiency + plan.teacherRoomStability'),
    ('soft-without-variety', '- plan.studentGroupSubjectVariety;', ';'),
    ('soft-without-stability', 'plan.teacherTimeEfficiency - plan.teacherRoomStability', 'plan.teacherTimeEfficiency'),
]


def main():
    source = ROOT / "spp"
    original = (source / "timetable.spp").read_text()
    for name, before, after in MUTANTS:
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        pattern = re.compile(r"\s*".join(re.escape(token) for token in before.split()))
        if len(pattern.findall(original)) != 1:
            raise RuntimeError(f"{name}: mutation point is missing or ambiguous")
        scratch = ROOT / ".scratch" / "mutants" / name
        candidate = scratch / "source"
        candidate.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / "timetable.app", candidate / "timetable.app")
        (candidate / "timetable.spp").write_text(pattern.sub(lambda _: after, original))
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
