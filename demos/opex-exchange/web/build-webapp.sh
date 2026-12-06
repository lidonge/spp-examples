#!/usr/bin/env bash
# Build the official OPEX web client (opexdev/web-app, MIT) for the S++ demo.
# Usage: web/build-webapp.sh OUT_DIR
# Environment: DEMO_BASE (URL base path baked into the build, default /demo/exchange),
#              WEBAPP_SRC (optional: an existing checkout of the pinned commit; otherwise it is downloaded).
# Needs node 20+ and npm. The pinned upstream commits are below; web/webapp-lock/package-lock.json pins every package (upstream ships none).
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
out="$(realpath -m "${1:?output directory}")"
webapp_sha=80f728ed33ff4787b717ae3ffc5c502186805791
jsapi_sha=2e66ac501fa5b33006c84d2d61cde88784f28fd3
base="${DEMO_BASE:-/demo/exchange}"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
if [[ -n "${WEBAPP_SRC:-}" ]]; then
    cp -r "$WEBAPP_SRC/." "$work/src"
else
    mkdir -p "$work/src"
    curl -sSfL --retry 5 "https://codeload.github.com/opexdev/web-app/tar.gz/$webapp_sha" | tar xz --strip-components=1 -C "$work/src"
fi
cd "$work/src"
rm -rf node_modules build
# js-api-client is a git dependency on its develop branch upstream; pin it to a commit tarball instead.
sed -i "s|\"js-api-client\": \"[^\"]*\"|\"js-api-client\": \"https://codeload.github.com/opexdev/js-api-client/tar.gz/$jsapi_sha\"|" package.json
for p in "$here"/webapp-patches/*.patch; do patch -p1 < "$p"; done
npm pkg set devDependencies.ajv=^8.17.1   # react-scripts 5 needs ajv 8 next to --legacy-peer-deps; the lock file was made with the same two edits
cp "$here/webapp-lock/package-lock.json" package-lock.json
npm ci --legacy-peer-deps --no-audit --no-fund
PUBLIC_URL="$base" GENERATE_SOURCEMAP=false CI=false NODE_OPTIONS=--max-old-space-size=4096 npm run build
# The only tradable asset besides CREDIT and JOY is not open yet: label CONV in the wallet.
python3 - <<'PY'
import json
p = "build/assets/locales/en/translation.json"
d = json.load(open(p))
d.setdefault("currency", {}).update({"CREDIT": "CREDIT", "JOY": "JOY", "CONV": "CONV (coming soon)"})
json.dump(d, open(p, "w"), ensure_ascii=False)
PY
rm -rf "$out"; mkdir -p "$out"; cp -r build/. "$out/"
echo "built $out"
