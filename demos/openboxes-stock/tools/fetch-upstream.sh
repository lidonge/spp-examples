#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source_path=${OPENBOXES_UPSTREAM:-$PWD/.scratch/upstream}
tag=v0.9.9-hotfix1
pin=50c8b9556fc0975cd7d6757d82701c329a1b3779
if [[ ! -d "$source_path/.git" ]]; then
    mkdir -p "$(dirname "$source_path")"
    git clone --quiet --depth 1 --branch "$tag" https://github.com/openboxes/openboxes.git "$source_path"
fi
test "$(git -C "$source_path" rev-parse HEAD)" = "$pin"
cmp LICENSE "$source_path/LICENSE.md"
realpath "$source_path"
