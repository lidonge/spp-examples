#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
upstream=$root/.scratch/upstream
commit=28e9335d6dd9eecdf7fa384ceb9141db8d6a746d
mkdir -p "$root/.scratch"
if [[ ! -d "$upstream/.git" ]]; then
    git clone https://github.com/cabberley/tariff-core.git "$upstream"
fi
[[ $(git -C "$upstream" rev-parse HEAD) == "$commit" ]]
grep -Fx "MIT License" "$upstream/LICENSE"
cmp "$root/oracle/UPSTREAM-LICENSE" "$upstream/LICENSE"
# the oracle needs Python 3.12 or later (upstream declares 3.13): ORACLE_PYTHON, default python3.12
