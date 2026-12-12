#!/bin/bash
# Build the oracle driver (oracle/driver, crate hs-oracle): path dependencies on the ORIGINAL pinned crates common_enums and common_utils.
# OpenSSL is built from source by the openssl "vendored" feature, so no system OpenSSL headers are needed.
set -e
cd "$(dirname "$0")/.."
tools/fetch-upstream.sh
. tools/env.sh
(cd oracle/driver && cargo build --release 2>&1 | tail -2)
