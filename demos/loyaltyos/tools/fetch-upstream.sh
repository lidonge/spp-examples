#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
pin=1387117be3035df4ae0ff4b347d2cd4b34f50fa4
upstream=.scratch/upstream
mkdir -p .scratch
if [[ ! -d "$upstream/.git" ]]; then
    git clone --quiet --depth 1 --branch v1.9.3 https://github.com/jvillatox/loyaltyos.git "$upstream"
    git -C "$upstream" config user.name Claude
    git -C "$upstream" config user.email noreply@anthropic.com
fi
test "$(git -C "$upstream" rev-parse HEAD)" = "$pin"
git -C "$upstream" diff --quiet HEAD
test "$(git -C "$upstream" show HEAD:LICENSE | sha256sum | cut -d' ' -f1)" = "$(sha256sum <"$upstream/LICENSE" | cut -d' ' -f1)"
test "$(head -n 1 "$upstream/LICENSE")" = "MIT License"
