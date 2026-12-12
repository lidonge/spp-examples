#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
upstream=$root/.scratch/upstream
commit=fbc68944b40cc75e804bcc5ad6aa3b50313a04dd
mkdir -p "$root/.scratch"
if [[ ! -d "$upstream/.git" ]]; then
    git clone --depth 1 https://github.com/bruxy70/Garbage-Collection.git "$upstream"
fi
[[ $(git -C "$upstream" rev-parse HEAD) == "$commit" ]]
grep -Fx "MIT License" "$upstream/LICENSE"
cmp "$root/oracle/UPSTREAM-LICENSE" "$upstream/LICENSE"
python3 -c "import dateutil"
