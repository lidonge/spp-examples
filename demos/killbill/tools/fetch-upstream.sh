#!/bin/bash
# Fetch the pinned Kill Bill source (Apache-2.0) into $KB_SRC. It is not stored in this repository.
set -e
cd "$(dirname "$0")/.."
COMMIT=66ad03152702c821b36693c3c92d06f3947618ca
DEST=${1:-${KB_SRC:-$PWD/.upstream/killbill}}
[ -f "$DEST/.commit" ] && [ "$(cat "$DEST/.commit")" = $COMMIT ] && exit 0
mkdir -p "$DEST"
curl -fsSL "${KB_URL:-https://github.com/killbill/killbill/archive/$COMMIT.tar.gz}" | tar xz -C "$DEST" --strip-components=1
echo $COMMIT > "$DEST/.commit"
