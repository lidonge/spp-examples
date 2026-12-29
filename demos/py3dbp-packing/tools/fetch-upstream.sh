#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
upstream=$root/.scratch/upstream
commit=31b9a40c78490da082bebde39a36e5327fb5191e
mkdir -p "$root/.scratch"
if [[ ! -d "$upstream/.git" ]]; then
    git init -q "$upstream"
    git -C "$upstream" remote add origin https://github.com/enzoruiz/3dbinpacking.git
fi
# A failed fetch can leave an initialized repository without a checkout.
if ! git -C "$upstream" rev-parse --verify --quiet HEAD >/dev/null; then
    git -C "$upstream" fetch --depth 1 origin "$commit"
    git -C "$upstream" checkout --quiet --detach "$commit"
fi
[[ $(git -C "$upstream" rev-parse HEAD) == "$commit" ]]
grep -Fx "The MIT License" "$upstream/LICENSE"
cmp "$root/oracle/UPSTREAM-LICENSE" "$upstream/LICENSE"
