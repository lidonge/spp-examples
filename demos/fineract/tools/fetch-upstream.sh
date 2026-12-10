#!/bin/bash
# Fetch the pinned Apache Fineract source (Apache-2.0) into $FINERACT_SRC. It is not stored in this repository.
set -e
cd "$(dirname "$0")/.."
COMMIT=cb93c4082cc1f3fb1100d0ab5e202fe168666de3
DEST=${1:-${FINERACT_SRC:-$PWD/.upstream/fineract}}
[ -f "$DEST/.commit" ] && [ "$(cat "$DEST/.commit")" = $COMMIT ] && exit 0
mkdir -p "$DEST"
curl -fsSL "${FINERACT_URL:-https://github.com/apache/fineract/archive/$COMMIT.tar.gz}" | tar xz -C "$DEST" --strip-components=1
echo $COMMIT > "$DEST/.commit"
