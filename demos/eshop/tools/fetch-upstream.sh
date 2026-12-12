#!/bin/bash
# Fetch the pinned dotnet/eShop source (MIT) into $ES_SRC. It is not stored in this repository.
set -e
cd "$(dirname "$0")/.."
COMMIT=f75cb1d7f56b6a65dbe0eb578a3e8317a542d6bd
DEST=${1:-${ES_SRC:-$PWD/.upstream/eshop}}
[ -f "$DEST/.commit" ] && [ "$(cat "$DEST/.commit")" = $COMMIT ] && exit 0
mkdir -p "$DEST"
curl -fsSL "${ES_URL:-https://github.com/dotnet/eShop/archive/$COMMIT.tar.gz}" | tar xz -C "$DEST" --strip-components=1
echo $COMMIT > "$DEST/.commit"
