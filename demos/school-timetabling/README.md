# school-timetabling school timetable score on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Timefold quickstarts school-timetabling, Java, Apache-2.0. 37 lines in scope (layout-neutral). |
| S++ lines | 33 effective lines: 22 declarations, 11 logic. S++ is 0.89 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 1,280 timetables (16,743 lessons), 8,960 compared scores, 0 differences against the unmodified Java constraint provider. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.89 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[school-timetabling](https://github.com/TimefoldAI/timefold-quickstarts/tree/main/use-cases/school-timetabling) is the school timetabling quickstart of Timefold (Apache-2.0): lessons of a subject, a teacher and a student group are put into weekly timeslots and rooms. This directory holds its score calculation (3 hard and 3 soft constraints) rewritten in S++, checked against the unmodified Java constraint provider on 1,280 random timetables (16,743 lessons) with 0 differences.

Oracle: TimefoldAI/timefold-quickstarts, commit 7f947ba3fbbecf44a43c62b3bac1d9b99d7c4762, Apache-2.0 licence (`oracle/UPSTREAM-LICENSE`).
Education: scheduling lessons for a school. Slice: the score of a timetable. The solver itself is not translated.

This is an in-process calculation; no database tables.

The oracle runs the upstream domain classes (`Lesson`, `Room`, `Timeslot`) and `TimetableConstraintProvider` with Timefold 2.9.0 (`oracle/Driver.java`). The per-constraint analysis of the solver is an enterprise feature, so the driver scores the timetable once with the whole provider and once per constraint with a provider restricted to that constraint. The Timefold service SDK, which the upstream constraint classes use only for metadata, is not on Maven Central; `oracle/stubs` replaces it with empty stand-ins.

| Constraint (upstream method) | Level and weight | Counts |
|---|---|---|
| `roomConflict` | hard 1 | each pair of lessons in the same timeslot and the same room |
| `teacherConflict` | hard 1 | each pair of lessons in the same timeslot with the same teacher |
| `studentGroupConflict` | hard 1 | each pair of lessons in the same timeslot with the same student group |
| `teacherRoomStability` | soft -1 | each pair of lessons of one teacher in different rooms |
| `teacherTimeEfficiency` | soft +1 | each lesson of a teacher directly followed by another lesson of the teacher on the same day |
| `studentGroupSubjectVariety` | soft -1 | each lesson directly followed by a lesson of the same subject and student group on the same day |

A lesson is directly followed by another when the other starts no earlier than the lesson ends and at most 30 minutes later (`Lesson.isDirectlyFollowedBy`, the break limit is inclusive). The relation is one-way and, as in the upstream join, a lesson is also compared with itself: a lesson in an empty timeslot (start equals end) directly follows itself.

Compared per timetable: the hard and soft part of the score of each of the 6 constraints and the total (8,960 values in all). `tools/difftest.py` prints timetables, lessons, compared scores and differences (0 differences). Fixtures: 2 to 14 timeslots on any of the 7 days (empty, 30, 45, 60 and 90 minute slots; with a follower slot added at a gap of 0, 29, 30 or 31 minutes), 1 to 4 rooms, teachers, student groups and subjects, 2 to 24 lessons, every lesson in one timeslot and one room. The oracle gives a non-zero score for each constraint in 880 to 1,042 of the 1,280 timetables.

Mutation check: 29 hand mutants of the S++ (pair selection, timeslot, room, teacher, group, subject and day tests, the break limit and its boundaries, the self comparison, the sums and signs of the totals) are compiled one by one and must differ from the original (`tools/mutate.py`, result in `evidence/mutants.log`): 29 caught, 0 survived.

Not translated: the platform metadata of every constraint (justifications, constraint groups, descriptions), the DTOs and the validation of the service, constraint weight overrides and the solver. The upstream solution class implements platform interfaces, so the driver scores the entities in a plain solution class. A lesson without timeslot or room is not scored by Timefold's `forEach` and is not a case here.

## Representation (the adapter, not business logic)

`tools/difftest.py` turns a timetable into rows. A lesson row carries the columns of its timeslot (code, day, start, end), because the upstream lesson holds its timeslot and the S++ filters read it directly. Times of day become minutes since midnight, the weekday its name. The rooms and timeslots themselves are not sent: the score only compares their identity.

## Lines of code (tools/loc.py, same rule both sides, code lines only)

Upstream: 23 logic lines (constraint provider 20, `Lesson.isDirectlyFollowedBy` 3) plus 14 declaration lines; S++: 11 logic lines plus 22 declaration lines (`evidence/loc.log`). S++ is 33 lines against 37, 0.89 times. The S++ logic is half of the Java logic. The S++ declarations are longer because the repository format puts every field on its own line, while a Java record header counts as one wrapped line, and because the S++ contract also lists the eight result fields that Timefold keeps in its score object. Pairs are written once as a filter over the lessons with a larger code, and "directly followed by" as a range test on the start, so no loop over pairs is needed.

## Language findings

* S++ has no time-of-day or instant type: `DateTime` is rejected (`DateTime has no defined semantics yet: use Date`), so the adapter sends minutes. Comparing and adding minutes with `int` is exact for this slice.
* A path through a participant-valued field is rejected inside a filter condition (`Undefined participant attribute slot.start`), although it compiles in a loop (`m.slot.end > l.slot.end`). The row therefore carries the slot columns itself.

## Run

Use Git, Python 3.10+ and JDK 25. The oracle also needs Maven 3.9+ and Timefold Solver Core 2.9.0. Set `MAVEN_REPO` separately if the solver and SDK use different caches. Replace the example paths. Set `SDK_M2` to a Maven repository with the dependencies listed in [build-spp.sh](tools/build-spp.sh).

    export JAVA_HOME="/path/to/jdk-25"
    export PATH="$JAVA_HOME/bin:$PATH"
    export BASIC_CLI_JAR="/path/to/spp-basic-cli.jar"
    export SDK_M2="$HOME/.m2/repository"
    export MAVEN_REPO="$SDK_M2"
    tools/fetch-upstream.sh && tools/build-oracle.sh && tools/build-spp.sh && tools/difftest.py && tools/mutate.py
    python3 tools/loc.py .scratch/upstream < tools/loc-slice.txt; python3 tools/loc.py --spp spp/timetable.spp

Checked with the S++ Basic command line built from spp-basic main at commit 5e34bb28 (2026-12-12).
