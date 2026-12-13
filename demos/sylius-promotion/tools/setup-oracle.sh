#!/bin/bash
# Build the PHP 8.3 docker image and install the composer packages of the oracle into .scratch/php (needs docker and internet once).
set -euo pipefail
cd "$(dirname "$0")/.."
docker build -q -t sylius-oracle-php:8.3 oracle
mkdir -p .scratch/php; cp oracle/composer.json .scratch/php/
docker run --rm -u "$(id -u):$(id -g)" -e COMPOSER_HOME=/tmp/c -v "$PWD/.scratch/php:/w" -w /w sylius-oracle-php:8.3 composer install --no-interaction --no-progress --ignore-platform-reqs
