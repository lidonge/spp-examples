# Hospital bed plan score

Unit compared against the Timefold quickstart `bed-allocation` (`BedAllocationConstraintProvider`, `Stay`): the score of a plan that
assigns patient stays (arrival and departure night, gender, age, required and preferred equipment, specialty) to beds of rooms of
departments. A stay with no bed counts only for the unassigned penalty.

| Constraint (upstream method) | Level and weight | Applies to |
|---|---|---|
| `sameBedInSameNight` | hard 1000 per shared night | each pair of stays on one bed |
| `differentGenderInSameGenderRoomInSameNight` | hard 1000 per shared night | each pair of stays of different genders in one `SAME_GENDER` room |
| `femaleInMaleRoom`, `maleInFemaleRoom` | hard 50 per night | a stay in a room limited to the other gender |
| `departmentMinimumAge`, `departmentMaximumAge` | hard 100 per night | a patient younger than the minimum or older than the maximum age of the department |
| `requiredPatientEquipment` | hard 50 per night and missing item | required equipment the room lacks |
| `assignEveryPatientToABed` | medium 1 per night | a stay without a bed |
| `preferredMaximumRoomCapacity` | soft 8 per night | the room is larger than the preferred capacity |
| `departmentSpecialty` | soft 10 per night | the department does not offer the specialty |
| `departmentSpecialtyNotFirstPriority` | soft 10 per night and priority above 1 | priority of the specialty in the department |
| `preferredPatientEquipment` | soft 50 per night and missing item | preferred equipment the room lacks |

A stay lasts `departure - arrival + 1` nights; two stays share `max(0, min(departures) - max(arrivals) + 1)` nights. A missing item is
counted once per entry of the stay's list (a duplicate entry counts twice), as upstream does.

Compared per plan: the score of each of the 12 constraints (hard, medium and soft part) and the total. Each constraint's score is read from
the unmodified upstream provider restricted to that one constraint (`oracle/Driver.java`), because the per-constraint analysis of the
solver is an enterprise feature; the total comes from the whole provider.

Not translated: the platform metadata of every constraint (justifications, constraint groups, descriptions), the DTOs and the validation
of the service, constraint weight overrides, pinned stays (they do not change the score) and the solver itself.
