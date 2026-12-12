#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
pin=384ae7bdab4ce1251df3a123f4bac10ed1aba81b
mkdir -p .scratch
if [[ ! -d .scratch/upstream/.git ]]; then
    git clone --no-checkout https://github.com/dkunall/claimpilot.git .scratch/upstream
    git -C .scratch/upstream config user.name Claude
    git -C .scratch/upstream config user.email noreply@anthropic.com
fi
git -C .scratch/upstream checkout --detach "$pin"
git -C .scratch/upstream show "$pin:LICENSE" > .scratch/upstream-LICENSE
grep -Fx 'MIT License' .scratch/upstream-LICENSE
test -z "$(git -C .scratch/upstream status --porcelain --untracked-files=no)"
