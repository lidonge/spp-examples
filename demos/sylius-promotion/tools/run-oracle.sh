#!/bin/bash
# Run the ORIGINAL Sylius promotion classes on a case file (PHP 8.3 in docker): tools/run-oracle.sh .scratch/grid.jsonl .scratch/expected-grid.jsonl
set -euo pipefail
cd "$(dirname "$0")/.."
tools/fetch-upstream.sh
SRC=${SYLIUS_SRC:-$PWD/.upstream/sylius}
docker run --rm ${ORACLE_DOCKER_ARGS:-} -u "$(id -u):$(id -g)" -v "$PWD/.scratch/php:/w:ro" -v "$SRC/src:/src:ro" -v "$PWD:/s" -w /s sylius-oracle-php:8.3 php /s/oracle/oracle.php "/s/$1" "/s/$2"
