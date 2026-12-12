# Paths used by the oracle scripts; override any of them before sourcing. Needs a Rust toolchain (rustup) on PATH.
export HS_SRC=${HS_SRC:-$PWD/.upstream/hyperswitch}          # pinned Hyperswitch source (tools/fetch-upstream.sh)
export CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$PWD/.scratch/target}
