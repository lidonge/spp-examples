#!/bin/bash
# Fetch the pinned juspay/hyperswitch source (Apache-2.0), tag 2026.12.04.0, into .upstream/hyperswitch. It is not stored in this repository.
# oracle/driver/Cargo.toml refers to its crates by the relative path ../../.upstream/hyperswitch.
set -e
cd "$(dirname "$0")/.."
COMMIT=ebe38bb12ec58ab2375b883f9b70baa0a409609d
DEST=$PWD/.upstream/hyperswitch
[ -f "$DEST/.commit" ] && [ "$(cat "$DEST/.commit")" = $COMMIT ] && exit 0
mkdir -p "$DEST"
curl -fsSL "${HS_URL:-https://github.com/juspay/hyperswitch/archive/$COMMIT.tar.gz}" | tar xz -C "$DEST" --strip-components=1
echo $COMMIT > "$DEST/.commit"
