# Garbage Collection (Home Assistant) on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Garbage-Collection (bruxy70), Python, MIT. 169 lines in scope (layout-neutral). |
| S++ lines | 142 effective lines: 39 declarations, 103 logic. S++ is 0.84 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 2,560 cases, 22,681 compared fields, 0 differences against the original Python. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.84 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[Garbage-Collection](https://github.com/bruxy70/Garbage-Collection) is a widely used Home Assistant custom component written in Python (MIT) that schedules household waste pickups. This directory holds its scheduling logic rewritten in S++: weekly, even or odd weeks, every n weeks, every n days, monthly (nth weekday, or weekday of the nth week, every n months) and annual collections, all restricted to a first..last month range, plus the "next pickup" decision (today's pickup is skipped after the expiry time or after it was collected). The S++ version is checked against the original Python on 2,560 cases with 0 differences.

| What | Where |
| --- | --- |
| S++ source (one file) | [`spp/collection.spp`](spp/collection.spp), APP declaration [`spp/collection.app`](spp/collection.app) |
| Case grid generator | [`oracle/cases.py`](oracle/cases.py) |
| Oracle: runs the unmodified upstream classes on the same cases | [`oracle/original.py`](oracle/original.py) |
| What is compared and the configuration errors it covers | [`specs/collection.md`](specs/collection.md) |
| Comparison, mutation check, line counts | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

The original Python is not copied into this repository. `tools/fetch-upstream.sh` clones it at the pinned commit `fbc68944b40cc75e804bcc5ad6aa3b50313a04dd`. The component is licensed under the MIT License, and so is this translation; see [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE). Home Assistant itself is not installed: the few framework names the module imports are replaced by inert stand-ins in `oracle/original.py`, and the upstream `sensor.py` and `helpers.py` run unmodified.

## Results

| Unit | Upstream | S++ scenario | Cases | Compared fields | Differences |
|---|---|---|---:|---:|---:|
| Schedule | `collection_schedule` with the four frequency classes | `collectionDates` | 1,280 | 20,121 | 0 |
| Next pickup | `update_state` / `get_next_date` | `nextCollection` | 1,280 | 2,560 | 0 |

* **2,560 cases, 22,681 compared fields, 0 differences** ([`evidence/difftest.txt`](evidence/difftest.txt)). The fixtures include unsorted weekday lists, wrapping month ranges (first month after last), non-canonical `m/d` dates, `02/29` and `04/31` (the upstream treats them as a configuration error and returns no dates), and a missing first date or period.
* **The grid catches deliberate bugs.** 37 hand mutants of the S++ (range filter, ISO week, weekday offsets, period arithmetic, annual date parsing, expiry rules, the choice of the next listed date) are listed in [`evidence/mutants.txt`](evidence/mutants.txt): all 37 are caught, 31 by differences and six by the generated code not terminating (four) or rejecting a valid request (two); the difftest counts those as caught.
* **Size: 169 lines of Python become 142 lines of S++ (0.84 times), counted by one layout-neutral rule on both sides.** Logic: 169 against 103 (0.61). Declarations: 0 against 39; the Python classes declare their fields by assignment inside the compared methods, so those lines are already in the 169, while S++ declares every input and output field once, in `Enum`, `Role` and `Contract`. Counting rule (identical on both sides): blank lines, comment lines, imports, docstrings, logging calls and lines that hold only delimiters are not counted, and a statement wrapped over several lines counts once; see [`tools/loc.py`](tools/loc.py), the compared functions are listed in [`tools/loc-slice.txt`](tools/loc-slice.txt) and the result is in [`evidence/loc.txt`](evidence/loc.txt). Not counted on the Python side: everything that is Home Assistant wiring (setup, restore, services, attributes, group and blank collections).
* The comparison covers a synthetic grid. It is evidence, not a proof of equivalence.

## What the S++ looks like

The week test of the weekly schedule is one calculate that returns whether the week is a collection week; the day within the week is a filter on the pickup list instead of a search loop:

```spp
Pickup hit = schedule.days[day.iso >= weekday].first;
int offset = schedule.due && hit != null ? hit.day.iso - weekday : -1;
```

Weekday and month names are enums with values (`Weekday(int iso)`, `Month(int number)`), the first pickup after today is one filter (`upcoming.dates[day >= from].first`), and the date arithmetic is operators (`d + 5 days`, `d.dayOfWeek`, `thisYear + 1 year`).

## Behaviour kept on purpose

Configuration errors in the upstream (`ValueError` or `TypeError` inside `_find_candidate_date`) end the schedule: no first date or period for every-n-days, and an `m/d` text that is not a day of 1900 for annual (so `02/29` never schedules). With forced week numbers, week 1 of a month that begins after the collection weekday lies in the previous month, which makes the upstream schedule loop yield the same earlier date forever; the grid keeps forced week numbers at 2 or more.

## Run

Use Git, JDK 25 and Python 3.10+ with `python-dateutil`. Set `BASIC_CLI_JAR` to the Community CLI jar and `SDK_M2` to a Maven repository with the dependencies in [build-spp.sh](tools/build-spp.sh).

    tools/fetch-upstream.sh && tools/build-spp.sh && tools/difftest.py && tools/mutate.py
    python3 tools/loc.py .scratch/upstream/ < tools/loc-slice.txt && python3 tools/loc.py --spp spp/collection.spp
