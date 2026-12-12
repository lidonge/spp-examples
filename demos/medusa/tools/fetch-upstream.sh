#!/bin/bash
# Fetch the pinned Medusa source (MIT, LICENSE in the repository root) into .upstream/medusa. It is not part of this repository.
# Only the two directories the oracle needs are extracted; none of the Enterprise Edition directories (see ENTERPRISE-LICENSE.md in the upstream root).
set -e
cd "$(dirname "$0")/.."
COMMIT=f3d5606e1913720219ac1c0d8cbf151763ffe78b
DEST=${1:-.upstream/medusa}
[ -f "$DEST/.commit" ] && [ "$(cat "$DEST/.commit")" = $COMMIT ] && exit 0
mkdir -p "$DEST"
curl -fsSL "${MEDUSA_URL:-https://github.com/medusajs/medusa/archive/$COMMIT.tar.gz}" | tar xz -C "$DEST" --strip-components=1 \
  --wildcards '*/LICENSE' '*/ENTERPRISE-LICENSE.md' '*/packages/core/utils/*' '*/packages/modules/promotion/src/utils/*'
echo $COMMIT > "$DEST/.commit"
