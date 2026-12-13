#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
upstream=$root/.scratch/upstream
commit=31b9a40c78490da082bebde39a36e5327fb5191e
mkdir -p "$root/.scratch"
if [[ ! -d "$upstream/.git" ]]; then
    git clone https://github.com/enzoruiz/3dbinpacking.git "$upstream"
fi
[[ $(git -C "$upstream" rev-parse HEAD) == "$commit" ]]
grep -Fx "The MIT License" "$upstream/LICENSE"
cmp "$root/oracle/UPSTREAM-LICENSE" "$upstream/LICENSE"
