#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
upstream=$root/.scratch/upstream
commit=7f947ba3fbbecf44a43c62b3bac1d9b99d7c4762
mkdir -p "$root/.scratch"
if [[ ! -d "$upstream/.git" ]]; then
    git clone https://github.com/TimefoldAI/timefold-quickstarts.git "$upstream"
    git -C "$upstream" checkout --quiet "$commit"
fi
[[ $(git -C "$upstream" rev-parse HEAD) == "$commit" ]]
grep -Fx "                                 Apache License" "$upstream/LICENSE.txt"
cmp "$root/oracle/UPSTREAM-LICENSE" "$upstream/LICENSE.txt"
