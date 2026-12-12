# Crop batch rule card (src/growth/domain/crop.go)

Create: crop type SEEDING or GROWING (else invalid type); container quantity > 0; TRAY needs cell > 0; POT ok; anything else
invalid container. Checked in that order (quantity before container type before tray cell).

Move(from, to, qty), in this order: source area unknown to the service; destination unknown; area rule (SEEDING to SEEDING or
GROWING, GROWING to GROWING, nothing else); same area; qty <= 0; the batch holds no plants in the source area; qty above the
plants there (both quantity failures give the same code). The destination gets plants added (initial area or an existing moved
area) or a new moved area with initial = qty and the source recorded.

Harvest(area, ALL | PARTIAL, produced, unit): area unknown or batch not in it; area not GROWING; unknown harvest type; ALL with no
plants there. ALL moves every plant of the area to the harvest store of that source area; PARTIAL moves none but still creates
the store. Grams add produced * 1000 for Kg, produced otherwise. Status: ARCHIVED when initial area empty and "moved areas
empty", ACTIVE otherwise.

Dump(area, qty): batch not in the area; qty above the plants there; qty <= 0 (checked in that order). Plants go to the trash entry
of that source area. Same status rule.

Original behaviour kept: (1) after a full harvest of a moved area the "moved areas empty" test looks at the harvested copy only, so
it is always true; (2) after a dump from a moved area the test compares the dumped copy with every other moved area, so a single
moved area that still holds plants counts as empty; (3) the harvest store is created by PARTIAL harvests too.
