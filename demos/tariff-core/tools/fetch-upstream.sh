#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
upstream=$root/.scratch/upstream
commit=28e9335d6dd9eecdf7fa384ceb9141db8d6a746d
mkdir -p "$root/.scratch"
if [[ ! -d "$upstream/.git" ]]; then
    git init -q "$upstream"
    git -C "$upstream" remote add origin https://github.com/cabberley/tariff-core.git
fi
# A failed fetch can leave an initialized repository without a checkout.
if ! git -C "$upstream" rev-parse --verify --quiet HEAD >/dev/null; then
    git -C "$upstream" fetch --depth 1 origin "$commit"
    git -C "$upstream" checkout --quiet --detach "$commit"
fi
[[ $(git -C "$upstream" rev-parse HEAD) == "$commit" ]]
grep -Fx "MIT License" "$upstream/LICENSE"
cmp "$root/oracle/UPSTREAM-LICENSE" "$upstream/LICENSE"
# the oracle needs Python 3.12 or later (upstream declares 3.13): ORACLE_PYTHON, default python3.12
