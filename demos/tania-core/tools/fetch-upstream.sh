#!/usr/bin/env bash
# Pin tania-core and fetch only the needed tree into .scratch/upstream.
set -euo pipefail
cd "$(dirname "$0")/.."
commit=334f10d8dd72cb095d2a1c8f16f440a7f28aaaba
dir=.scratch/upstream
if [ ! -d "$dir/.git" ]; then
    mkdir -p "$dir" && git -C "$dir" init -q
    git -C "$dir" remote add origin https://github.com/usetania/tania-core
fi
git -C "$dir" fetch -q --depth 1 origin "$commit"
git -C "$dir" checkout -q FETCH_HEAD
grep -q "Apache License" "$dir/LICENSE"
cmp oracle/UPSTREAM-LICENSE "$dir/LICENSE"
mkdir -p "$dir/oracledriver"
cp oracle/driver.go "$dir/oracledriver/main.go"
