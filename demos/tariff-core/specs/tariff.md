# Tariff block pricing and rate selection

Units compared against the upstream `tariff-core` engine (`src/tariff_core`):

| Unit | Upstream | S++ scenario |
|---|---|---|
| Block allocation | `engine/blocks.py: allocate_blocks` | `allocate` (checks `blocksValid`, `blocksComplete`, calculate `allocateBlocks`) |
| Block reset key | `engine/blocks.py: block_period_key` | `blockPeriodKey` |
| Rate selection | `engine/rates.py: select_component`, `_rate`; `schedule.py: season_at`, `matches_schedule` | `selectComponent` |

Block allocation: quantity fills the tiers from the threshold position already used; with `prorate` the limits of a month, quarter
or year tier scale with the days of the billing period over 365-day years. Rejected (upstream raises `ValueError`): no tiers, a negative
quantity or used amount, and quantity left over because the last tier has a limit.
Prorating divides in Decimal's 28 significant digits upstream; the S++ computes `limit * days * parts / 365` at 20 decimals.
The difftest therefore compares prorated quantities rounded half-even to 12 decimals (all other numbers exactly).

Rate selection: among usage components of the plan that are not stacked and match register and direction, whose season (if any) is the
season of the date and whose schedule (if any) contains the local time, the one with a schedule beats the one with only a season beats
the one with neither; equals go to the first. The rate is the first block tier, or the resolved dynamic rate
`(value * multiplier + adder) * unit_scale` (no rate when the entity is not resolved), or the plain rate. Seasons are `MM-DD` ranges
that may wrap the year end; a window ending before it starts runs past midnight and belongs to the day it started on; with holidays
treated as weekend a holiday counts as Saturday (the holiday dates are given, as upstream gets them from the optional `holidays` library).

Not translated: the dead branch of `allocate_blocks` after the loop (it can only run when the last tier is open ended, and then nothing
is left over), the finite-number checks (JSON has no NaN), the no-op `continue`, time zone conversion (`to_local`; the fixtures use a
plan in UTC and give local date and seconds), `rate_at` and `forecast` (minute-by-minute look-ahead), billing, demand and fixed charges,
parsing. A block-priced component with no tiers (upstream raises) is not in the grid.
