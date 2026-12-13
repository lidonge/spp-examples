# Gap: absent list inside a list element is null, not empty

`r.spp` iterates `for (int k : c.placed)` over `Crate[] crates` where a request element leaves `placed` out.
Expected (cheat sheet 4, "Null / default": a list left out of a request, also inside a list element, is empty): no iterations.
Actual (Basic CLI of 12-13): NullPointerException in the generated `for (var k : c.getPlaced())`.
`{"pack":{"crates":[{"name":"a"}]}}` fails, `{"pack":{"crates":[{"name":"a","placed":[2,3]}]}}` gives total 5.
`.length` and `+=` on the absent list work (null-safe), only `for` does not.
The difftest therefore sends `"placed": [], "unfit": []` for every crate.
