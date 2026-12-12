#!/bin/bash
# Pinned sources, never stored in this repo:
#  - formancehq/ledger (MIT) commit 100aca4c69f7250111f37fdd87d9309515ed95ea -> $UPSTREAM_DIR/formance (the ledger server, oracle of the session test)
#  - formancehq/numscript (MIT) v0.1.3 (the version the ledger go.mod pins) -> $UPSTREAM_DIR/numscript, from the Go module proxy (module zip incl. LICENSE)
set -e
LC=100aca4c69f7250111f37fdd87d9309515ed95ea
source "$(dirname "$0")/env.sh"
L=$UPSTREAM_DIR/formance
if [ ! -f $L/.commit ] || [ "$(cat $L/.commit)" != $LC ]; then
  mkdir -p $L; curl -fsSL "${FM_URL:-https://github.com/formancehq/ledger/archive/$LC.tar.gz}" | tar xz -C $L --strip-components=1; echo $LC > $L/.commit
fi
N=$UPSTREAM_DIR/numscript
if [ ! -d "$N/github.com/formancehq/numscript@v0.1.3" ]; then
  mkdir -p $N; cd $N; curl -fsS -o m.zip ${GOPROXY_ZIP:-https://proxy.golang.org}/github.com/formancehq/numscript/@v/v0.1.3.zip; unzip -qo m.zip; chmod -R u+w .
fi
