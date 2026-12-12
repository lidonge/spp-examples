# Collection schedule and next pickup

Units compared against the upstream sensor classes (`custom_components/garbage_collection/sensor.py`):

| Unit | Upstream | S++ scenario |
|---|---|---|
| Schedule | `collection_schedule(date1, date2)` of Weekly, Daily, Monthly and Annual collections, with `move_to_range` and `date_inside` for the first/last month filter | `collectionDates` |
| Next pickup | `update_state` with `get_next_date`: first listed date from today, skipping today after the expiry time or the last collection | `nextCollection` |

Configuration errors in the upstream (`ValueError`/`TypeError` raised inside `_find_candidate_date`) end the schedule: no first
date or period for every-n-days, an `m/d` text that is not a day of 1900 for annual (so 02/29 never schedules). The oracle
contains both.

Absent numbers read as 0 in S++: an absent `expireAfter` and `00:00:00` both mean "no expiry", as upstream.
Upstream loops forever for forced week numbers when week 1 of the month starts in the previous month, so the grid keeps
forced week numbers at 2 or more.
