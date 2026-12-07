#!/usr/bin/env python3
"""Rebuild the published performance CSV files from the raw benchmark logs.

usage: extract-perf-csv.py LOG_DIR OUT_DIR

LOG_DIR holds raw-N.log (generated raw path), hosted-T-N.log (hosted direct path, T callers, run N)
and fin-N.log (coordinator layer), N = 1..6, as written by the benchmark scripts. Only lines that
start with `generated RAW pass=`, `generated COORDINATOR pass=` or `HOSTED` are read.
"""
import csv, re, sys
from pathlib import Path

log_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
out_dir.mkdir(parents=True, exist_ok=True)
STAGES = ['REQUEST_CODEC', 'ENVELOPE', 'ORDER_AND_DISPATCH', 'DECODE', 'BIND', 'EXECUTE', 'RESULT',
          'FINISH', 'RETIRE_TO_VOTE', 'VOTE_AND_RETURN', 'CLIENT_PARSE']


def kv(text):
    return dict(item.split('=', 1) for item in text.split() if '=' in item)


def passes(prefix, stages):
    rows = []
    for log in sorted(log_dir.glob(prefix + '-?.log')):
        run = int(re.search(r'-(\d)\.log$', log.name).group(1))
        for line in log.read_text(errors='replace').splitlines():
            m = re.match(r'generated (?:RAW|COORDINATOR) pass=(\d+) (\w+) n=(\d+) (.*)', line)
            if m:
                d = kv(m.group(4))
                row = [run, int(m.group(1)), m.group(2), int(m.group(3)), d['wall'], d['p50'], d['p99'],
                       d['orders_s'], d['caller_bytes']] + [d.get(s, '') for s in stages]
                rows.append(row)
    return rows


head = ['run', 'pass', 'segment', 'commands', 'avg_us_per_command', 'p50_us', 'p99_us',
        'commands_per_s', 'caller_bytes_per_command']
for name, prefix, stages in (('opex-generated-raw-passes.csv', 'raw', ['BIND', 'EXECUTE', 'RESULT', 'FINISH']),
                             ('opex-coordinator-passes.csv', 'fin', STAGES)):
    with open(out_dir / name, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(head + ['stage_' + s.lower().replace('order_and_dispatch', 'dispatch') + '_us' for s in stages])
        w.writerows(passes(prefix, stages))

rows = []
for log in log_dir.glob('hosted-*-?.log'):
    callers, run = map(int, re.match(r'hosted-(\d+)-(\d+)\.log', log.name).groups())
    for line in log.read_text(errors='replace').splitlines():
        if line.startswith('HOSTED'):
            d = kv(re.sub(r'(rejected|cpuPerCaller)=(\{[^}]*\}|\[[^\]]*\])', '', line))
            rows.append([callers, run, d['entry/s'], d['fills/s'], d['rounds/s'], d['p50us'], d['p99us'],
                         d['meanMonitorUs'], d['allocB/cmd'], d['allocMB/s'], d['admitted'], d['offered'],
                         d['fills'], d['crossed']])
            break
with open(out_dir / 'opex-hosted-direct-runs.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['callers', 'run', 'orders_entered_per_s', 'fills_per_s', 'commands_offered_per_s', 'p50_us',
                'p99_us', 'mean_monitor_wait_us', 'alloc_bytes_per_command', 'alloc_mb_per_s', 'admitted',
                'offered', 'fills', 'crossed'])
    w.writerows(sorted(rows, key=lambda r: (r[0], r[1])))
