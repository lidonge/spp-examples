#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
upstream=$root/.scratch/upstream
commit=fbc68944b40cc75e804bcc5ad6aa3b50313a04dd
mkdir -p "$root/.scratch"
if [[ ! -d "$upstream/.git" ]]; then
    git init -q "$upstream"
    git -C "$upstream" remote add origin https://github.com/bruxy70/Garbage-Collection.git
fi
# A failed fetch can leave an initialized repository without a checkout.
if ! git -C "$upstream" rev-parse --verify --quiet HEAD >/dev/null; then
    git -C "$upstream" fetch --depth 1 origin "$commit"
    git -C "$upstream" checkout --quiet --detach "$commit"
fi
[[ $(git -C "$upstream" rev-parse HEAD) == "$commit" ]]
grep -Fx "MIT License" "$upstream/LICENSE"
cmp "$root/oracle/UPSTREAM-LICENSE" "$upstream/LICENSE"
python3 -c "import dateutil"
