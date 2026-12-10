#!/bin/bash
# Fetch the pinned Solidus source (BSD-3-Clause) into $SOLIDUS_SRC. It is not stored in this repository.
set -e
cd "$(dirname "$0")/.."
COMMIT=92907db2d0b5d717968f73e06e83c8c9f1e44de8
DEST=${1:-${SOLIDUS_SRC:-$PWD/.upstream/solidus}}
[ -f "$DEST/.commit" ] && [ "$(cat "$DEST/.commit")" = $COMMIT ] && exit 0
mkdir -p "$DEST"
curl -fsSL "${SOLIDUS_URL:-https://github.com/solidusio/solidus/archive/$COMMIT.tar.gz}" | tar xz -C "$DEST" --strip-components=1
echo $COMMIT > "$DEST/.commit"
