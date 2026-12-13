#!/usr/bin/env python3
"""Run the unmodified py3dbp Packer on JSON-lines cases and print what it packed."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".scratch/upstream"))
from py3dbp import Bin, Item, Packer  # noqa: E402


def pack(case):
    packer = Packer()
    for b in case["bins"]:
        packer.add_bin(Bin(b["name"], b["width"], b["height"], b["depth"], b["maxWeight"]))
    for i in case["items"]:
        packer.add_item(Item(i["name"], i["width"], i["height"], i["depth"], i["weight"]))
    packer.pack(bigger_first=case["biggerFirst"], distribute_items=case["distribute"],
                number_of_decimals=case["places"])
    return {"crates": [
        {"name": b.name,
         "placed": [{"name": i.name, "x": i.position[0], "y": i.position[1], "z": i.position[2], "rotation": i.rotation_type}
                    for i in b.items],
         "unfit": [i.name for i in b.unfitted_items]}
        for b in packer.bins]}


def text(value):
    return str(value)


def main():
    for line in sys.stdin:
        result = pack(json.loads(line))
        print(json.dumps(result, default=text))


if __name__ == "__main__":
    main()
