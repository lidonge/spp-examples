#!/bin/bash
# Bundle the ORIGINAL Medusa sources (pinned commit, MEDUSA_SRC) into one CJS file with esbuild (build.mjs). No upstream file is edited; only the module wiring
# is replaced: @medusajs/framework/utils -> shim-utils.ts (re-exports the original enums, MathBN, calculateAdjustmentAmountFromPromotion, MedusaError),
# ../common -> shim-common.ts (the original isDefined, pickValueFromObject, trimZeros), @models -> stub-models.ts, ../validations -> stub-validations.ts
# (target rules are out of scope). The *.in files hold the upstream location as @SRC@.
set -e
cd "$(dirname "$0")"
SRC=${MEDUSA_SRC:?set MEDUSA_SRC to the Medusa checkout (tools/fetch-upstream.sh writes .upstream/medusa)}
for f in entry shim-utils shim-common; do sed "s#@SRC@#$SRC#g" $f.ts.in > $f.ts; done
node build.mjs
