#!/usr/bin/env bash
# Test fresh checkouts after the upstream default branch has advanced, entirely offline.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export GIT_ALLOW_PROTOCOL=file
export GIT_AUTHOR_NAME="Test Author" GIT_COMMITTER_NAME="Test Author"
export GIT_AUTHOR_EMAIL="test@example.org" GIT_COMMITTER_EMAIL="test@example.org"
if (( $# == 0 )); then set -- tariff-core py3dbp-packing garbage-collection; fi
for demo in "$@"; do
    root=$work/$demo
    repo=$root/source
    mkdir -p "$root/tools" "$root/oracle"
    cp "demos/$demo/oracle/UPSTREAM-LICENSE" "$root/oracle/"
    git init -q "$repo"
    cp "$root/oracle/UPSTREAM-LICENSE" "$repo/LICENSE"
    git -C "$repo" add LICENSE
    git -C "$repo" commit -qm "Pinned release"
    pin=$(git -C "$repo" rev-parse HEAD)
    git -C "$repo" commit -q --allow-empty -m "Next release"
    sed -E "s|^commit=.*|commit=$pin|; s|https://[^ ]+\.git|file://$repo|" \
        "demos/$demo/tools/fetch-upstream.sh" > "$root/tools/fetch-upstream.sh"
    bash "$root/tools/fetch-upstream.sh"
    test "$(git -C "$root/.scratch/upstream" rev-parse HEAD)" = "$pin"
    mv "$repo" "$repo.offline"
    bash "$root/tools/fetch-upstream.sh"
done
