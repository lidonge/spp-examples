#!/usr/bin/env python3
"""Summary table of the per-demo PostgreSQL throughput runs.
  tools/perf/summarize.py [RESULTS_DIR ...]      default: perf-results/*  (each folder = one toolchain label)
Columns: demo, scenario, ops/s (median of the timed passes), passes, spread ((max-min)/median over the passes), failures, check."""
import glob, os, statistics, sys

def load(path):
    rows, meta, verify, failures = [], {}, "", 0
    for line in open(path):
        line = line.rstrip("\n")
        if line.startswith("#"):
            for kv in line[1:].split():
                if "=" in kv: meta.setdefault(kv.split("=", 1)[0], kv.split("=", 1)[1])
        elif line.startswith("RESULT\t"):
            f = line.split("\t"); rows.append((f[1], f[2], float(f[6]))); failures += int(f[7])
        elif line.startswith("VERIFY\t"): verify = line.split("\t")[2]
    return rows, meta, verify, failures

def main(dirs):
    dirs = dirs or sorted(d for d in glob.glob("perf-results/*") if os.path.isdir(d))
    for d in dirs:
        print(f"== {d}")
        table = [("demo", "scenario", "ops/s", "passes", "spread", "fail", "check")]
        for path in sorted(glob.glob(os.path.join(d, "*.tsv"))):
            rows, meta, verify, failures = load(path)
            if not rows:
                table.append((os.path.basename(path)[:-4], "(no result)", "-", "0", "-", "-", "-")); continue
            v = [r[2] for r in rows]; med = statistics.median(v)
            table.append((rows[0][0], rows[0][1], f"{med:,.1f}", str(len(v)), f"{(max(v) - min(v)) / med * 100:.1f}%", str(failures), verify or "-"))
        w = [max(len(r[i]) for r in table) for i in range(len(table[0]))]
        for r in table: print("  ".join(c.ljust(w[i]) if i < 2 or i == 6 else c.rjust(w[i]) for i, c in enumerate(r)))

main(sys.argv[1:])
