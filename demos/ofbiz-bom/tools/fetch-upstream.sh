#!/bin/bash
# Fetch the pinned Apache OFBiz framework source (Apache-2.0) into $OFB_SRC. It is not stored in this repository.
set -e
cd "$(dirname "$0")/.."
COMMIT=60ca334481a9a83f94ec9b58eb81b9bae6719068
DEST=${1:-${OFB_SRC:-$PWD/.upstream/ofbiz}}
[ -f "$DEST/.commit" ] && [ "$(cat "$DEST/.commit")" = $COMMIT ] && exit 0
mkdir -p "$DEST"
curl -fsSL "${OFB_URL:-https://github.com/apache/ofbiz-framework/archive/$COMMIT.tar.gz}" | tar xz -C "$DEST" --strip-components=1
echo $COMMIT > "$DEST/.commit"
