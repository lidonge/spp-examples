# Gap: unset decimal field of a list element is null in arithmetic

`r.spp` reads `c.load + 1` for `Crate[] crates` where a request element leaves `load` out.
Expected (cheat sheet 4: an unset numeric incl. BigDecimal reads 0): `over` false.
Actual: NullPointerException `BigDecimal.add` on `Crate.getLoad()` null; `"load": 0` in the request works.
The difftest therefore sends `"load": "0"` for every crate.

Also hit by `pack.pivot = new Spot();` (a role with decimal fields): its decimals are null, `pack.pivot.x + 1` is a NullPointerException.
