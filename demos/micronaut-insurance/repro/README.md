# Compiler gaps found in this slice (minimal repros)

Run `tools/repro.sh` (needs BASIC_CLI_JAR, SDK_M2 and JDK 25; it builds `repro/null-collection` with the slice runner for domain `gap`).

1. `null-collection`: a `for` over an array field that the request leaves out (never assigned) throws
   `NullPointerException` (`Bag.getMarks()` is null). Request `{"scenario":"sumUp","request":{"bag":{}}}`.
   Expected: empty loop (an unset array is empty, like an unset number is 0). The slice passes `"markups": []` explicitly.
2. `null-decimal-compound`: `bag.total += mark` throws `NullPointerException` when `total` is an unset decimal
   (`BigDecimal.add` on null), although the cheat sheet states that an unset numeric reads 0.
   Request `{"scenario":"sumUp","request":{"bag":{"marks":[1.50]}}}`. The Tania slice sends `grams: 0` for rows opened by
   `plots += {...}` because that appended element leaves `grams` null.
