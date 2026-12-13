# Packing parcels into crates

Unit compared against the upstream `py3dbp` module (`py3dbp/main.py`, `py3dbp/auxiliary_methods.py`):

| Upstream | S++ |
|---|---|
| `Packer.pack(bigger_first, distribute_items, number_of_decimals)` with `pack_to_bin`, `Bin.put_item`, `Item.get_dimension`, `intersect`, `set_to_decimal` | scenario `packParcels` (one calculate `packAll`) |

Behaviour kept as it is upstream, including its oddities:

- Sizes and weights are rounded half-even to `number_of_decimals`; volumes are rounded again before the stable sort of crates
  and parcels (ascending, or descending with `bigger_first`, equal volumes keep their order).
- The first parcel of an empty crate goes to the corner; every later parcel is tried at the three pivots (width, height, depth side)
  of every parcel already in the crate, axis by axis.
- At a pivot only the first rotation that lies inside the crate is tried, never the others; an overlap or the weight limit ends the try.
- An overweight parcel keeps the pivot as its position (upstream does not restore it), an overlapping one gets its position back.
- Parcels are shared between crates: without `distribute_items` a parcel placed in one crate is tried again in the next, and the
  position and rotation of that one object change for both. The S++ keeps the same sharing (crates hold the parcels, not copies).
- With `distribute_items` the parcels placed in a crate are not offered to the later crates.

Not translated: `add_bin`, `add_item`, `string` (bookkeeping and display text).
Sizes are limited to what upstream can quantize (28 digits); the grid stays far inside.
