#!/bin/bash
# Build and start the ORIGINAL Formance Ledger v3 (pinned commit, see fetch-upstream.sh) as a single bootstrap node for tools/oracle-sessions.py.
# usage: tools/ledger-server.sh build|start|stop     env: FM_WORK (build caches, binary, node data; default ~/.cache/formance-oracle), FM_HTTP (default 19000)
set -e
cd "$(dirname "$0")/.."; source tools/env.sh
W=${FM_WORK:-$HOME/.cache/formance-oracle}; P=${FM_HTTP:-19000}; mkdir -p $W/run
case "$1" in
  build) tools/fetch-upstream.sh
         (cd $UPSTREAM_DIR/formance && GOPATH=$W/gopath GOCACHE=$W/gocache go build -o $W/ledger .) ;;
  start) cd $W/run && rm -rf wal data
         nohup ../ledger run --node-id 1 --cluster-id fm-oracle --bind-addr 127.0.0.1:17777 --grpc-port 18888 --wal-dir ./wal --data-dir ./data --http-port $P --bootstrap > node.log 2>&1 &
         echo $! > node.pid
         for i in $(seq 60); do curl -sf localhost:$P/health >/dev/null && { echo "ledger up on :$P"; exit 0; }; sleep 1; done; echo "ledger did not start"; exit 1 ;;
  stop)  kill "$(cat $W/run/node.pid)" ;;
esac
