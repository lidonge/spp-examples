# flight-crew-scheduling airline crew roster score on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Timefold quickstarts flight-crew-scheduling, Java, Apache-2.0. 52 lines in scope (layout-neutral). |
| S++ lines | 44 effective lines: 30 declarations, 14 logic. S++ is 0.85 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 1,280 rosters (11,409 seat assignments), 8,960 compared scores, 0 differences against the unmodified Java constraint provider. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.85 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[flight-crew-scheduling](https://github.com/TimefoldAI/timefold-quickstarts/tree/main/use-cases/flight-crew-scheduling) is the airline crew rostering quickstart of Timefold (Apache-2.0): crew members are assigned to the seats of flights. This directory holds its score calculation (4 hard and 2 soft constraints) rewritten in S++, checked against the unmodified Java constraint provider on 1,280 random rosters (11,409 seat assignments) with 0 differences.

Oracle: TimefoldAI/timefold-quickstarts, commit 7f947ba3fbbecf44a43c62b3bac1d9b99d7c4762, Apache-2.0 licence (`oracle/UPSTREAM-LICENSE`).
Aviation: assigning crew to flights. Slice: the score of a roster. The solver itself is not translated.

This is an in-process calculation; no database tables.

The oracle runs the upstream domain classes (`Airport`, `Employee`, `Flight`, `FlightAssignment`) and `FlightCrewSchedulingConstraintProvider` with Timefold 2.9.0 (`oracle/Driver.java`). The per-constraint analysis of the solver is an enterprise feature, so the driver scores the roster once with the whole provider and once per constraint with a provider restricted to that constraint. The Timefold service SDK, which the upstream constraint classes use only for metadata, is not on Maven Central; `oracle/stubs` replaces it with empty stand-ins.

| Constraint (upstream method) | Level and weight | Counts |
|---|---|---|
| `requiredSkill` | hard 100 | an assignment whose crew member lacks the skill of the seat |
| `flightConflict` | hard 10 | each pair of assignments of one crew member whose flights overlap in time |
| `transferBetweenTwoFlights` | hard 1 | each pair of consecutive assignments of a crew member (none of theirs departs in between) where the next flight does not leave from the airport the earlier one landed at |
| `employeeUnavailability` | hard 10 | an assignment whose flight touches a day (UTC date of departure to UTC date of arrival, both included) on which the crew member is unavailable |
| `firstAssignmentNotDepartingFromHome` | soft 1000 | a first assignment of a crew member (earliest departure, every one of a tie) that does not depart from their home airport |
| `lastAssignmentNotArrivingAtHome` | soft 1000 | a last assignment of a crew member (latest departure, every one of a tie) that does not arrive at their home airport |

Overlap is the half-open test `start < other end and other start < end`, so flights that only touch do not conflict. Two seats of the same flight held by one crew member conflict, as upstream.

Compared per roster: the hard and soft part of the score of each of the 6 constraints and the total (8,960 values in all). `tools/difftest.py` prints rosters, assignments, compared scores and differences (0 differences). Fixtures: 2 to 5 airports, 1 to 6 crew members with 0 to 3 of 4 skills and 0 to 3 days off, 1 to 8 flights of 30 minutes to 15 hours over 5 days (so that many cross midnight), a third of them starting exactly when another lands, 30 minutes before, 5 or 60 minutes after, or together with another departure, 1 to 3 seats per flight each with a random required skill and crew member. The oracle gives a non-zero score for each constraint in 799 to 1,217 of the 1,280 rosters.

Mutation check: 31 hand mutants of the S++ (skill test and weight, pair selection and boundaries of the overlap, the day range of the unavailability, first and last assignment with ties, the transfer pair with its intermediate departure, airports, weights and totals) are compiled one by one and must differ from the original (`tools/mutate.py`, result in `evidence/mutants.log`): 31 caught, 0 survived.

Not translated: the platform metadata of every constraint (justifications, constraint groups, descriptions), the DTOs and the validation of the service, constraint weight overrides and the solver. The upstream solution class implements platform interfaces, so the driver scores the entities in a plain solution class. Airport coordinates are not used by the score. All timestamps are UTC (upstream names its dates "UTC" but takes the local date of the offset date time), and a flight does not arrive before it departs (`Employee.isAvailable` throws otherwise).

## Representation (the adapter, not business logic)

`tools/difftest.py` turns a roster into rows. A leg row (one seat assignment) carries the columns of its flight: airports, departure and arrival as minutes since the epoch, and the UTC dates of both. A crew member row carries the home airport and the list of skills; days off are rows of their own. Flights are not sent separately and the airports are plain codes: the score only compares them.

## Lines of code (tools/loc.py, same rule both sides, code lines only)

Upstream: 40 logic lines (constraint provider 20, `FlightAssignment` 12, `Employee` 4, `Flight` 4) plus 12 declaration lines; S++: 14 logic lines plus 30 declaration lines (`evidence/loc.log`). S++ is 44 lines against 52, 0.85 times. The S++ logic is a third of the Java logic: the upstream accessors that read the flight through the assignment and the skill and availability methods of the employee disappear into filters. The S++ declarations are longer because the repository format puts every field on its own line, while a Java record header counts as one wrapped line, and because the S++ contract also lists the eight result fields that Timefold keeps in its score object.

## Language findings

* S++ has no time-of-day or instant type: `DateTime` is rejected (`DateTime has no defined semantics yet: use Date`), so the adapter sends minutes since the epoch (exact for the minute-resolution data here) and the UTC dates as `Date`.
* A path through a participant-valued field is rejected inside a filter condition (`Undefined participant attribute slot.start`), although it compiles in a loop. The leg row therefore carries the flight columns itself.
* Not a gap, noted for the translation: `x in [d1, d2]` on a `Date` field inside a filter replaces the upstream day-by-day `datesUntil` scan, and `>` on Strings orders a pair once (the larger code), which replaces `forEachUniquePair`.

## Run

Use Git, Python 3.10+ and JDK 25. The oracle also needs Maven 3.9+ and Timefold Solver Core 2.9.0. Set `MAVEN_REPO` separately if the solver and SDK use different caches. Replace the example paths. Set `SDK_M2` to a Maven repository with the dependencies listed in [build-spp.sh](tools/build-spp.sh).

    export JAVA_HOME="/path/to/jdk-25"
    export PATH="$JAVA_HOME/bin:$PATH"
    export BASIC_CLI_JAR="/path/to/spp-basic-cli.jar"
    export SDK_M2="$HOME/.m2/repository"
    export MAVEN_REPO="$SDK_M2"
    tools/fetch-upstream.sh && tools/build-oracle.sh && tools/build-spp.sh && tools/difftest.py && tools/mutate.py
    python3 tools/loc.py .scratch/upstream < tools/loc-slice.txt; python3 tools/loc.py --spp spp/crew.spp

Checked with the S++ Basic command line built from spp-basic main at commit 5e34bb28 (2026-12-12).
