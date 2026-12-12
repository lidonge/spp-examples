# Shared settings. UPSTREAM_DIR holds the pinned upstream sources and the Go caches (never stored in this repository).
export UPSTREAM_DIR=${UPSTREAM_DIR:-$HOME/.cache/formance-upstream}
export NS_SRC=$UPSTREAM_DIR/numscript/github.com/formancehq/numscript@v0.1.3
[ -n "$GO_HOME" ] && export PATH=$GO_HOME/bin:$PATH     # Go 1.27 or newer
export GOPROXY=${GOPROXY:-https://proxy.golang.org,direct} GOTOOLCHAIN=local GOPATH=$UPSTREAM_DIR/gopath GOCACHE=$UPSTREAM_DIR/gocache GOFLAGS=-buildvcs=false
