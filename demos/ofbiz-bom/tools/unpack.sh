#!/bin/bash
# cases/grid.jsonl and expected/grid.jsonl are stored gzipped (14 MB and 4.6 MB plain); unpack them next to the archives.
cd "$(dirname "$0")/.."
for f in cases/grid.jsonl expected/grid.jsonl; do [ -f $f ] || gunzip -k $f.gz; done
