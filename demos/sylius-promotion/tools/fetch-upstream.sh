#!/bin/bash
# Fetch the pinned Sylius source (MIT) into $SYLIUS_SRC (default .upstream/sylius). It is not stored in this repository.
set -euo pipefail
cd "$(dirname "$0")/.."
COMMIT=8d7541712ee4d379ede236b6917aa86391f05d12   # tag v2.3.3
DEST=${SYLIUS_SRC:-$PWD/.upstream/sylius}
if [ ! -d "$DEST/.git" ]; then
  git clone --quiet --depth 1 --branch v2.3.3 "${SYLIUS_URL:-https://github.com/Sylius/Sylius.git}" "$DEST"
fi
[ "$(git -C "$DEST" rev-parse HEAD)" = $COMMIT ] || { echo "Sylius source is not at $COMMIT" >&2; exit 1; }
cmp LICENSE "$DEST/LICENSE"
