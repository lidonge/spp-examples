#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
scratch=$root/.scratch
upstream=$scratch/upstream
tag=v0.25.2
commit=dd8f550953314a0bf953db2a7fc53d09f49930b4
mkdir -p "$scratch"
if [[ ! -d "$upstream/.git" ]]; then
    git clone --branch "$tag" --depth 1 https://github.com/cboxdk/laravel-tax.git "$upstream"
    git -C "$upstream" config user.name Claude
    git -C "$upstream" config user.email noreply@anthropic.com
fi
[[ $(git -C "$upstream" rev-parse HEAD) == "$commit" ]]
[[ -z $(git -C "$upstream" status --porcelain) ]]
grep -Fx 'MIT License' "$upstream/LICENSE"
cmp "$root/LICENSE" "$upstream/LICENSE"

php=${PHP_BIN:-$scratch/php}
composer=${COMPOSER_PHAR:-$scratch/composer.phar}
if [[ "$php" == "$scratch/php" && ! -x "$php" ]]; then
    archive=php-8.4.28-cli-linux-x86_64.tar.gz
    curl -fsSLo "$scratch/$archive" "https://dl.static-php.dev/v3/php-bin/common/$archive"
    (cd "$scratch" && printf '%s  %s\n' c371e7fda20e727256117e1856959a8dc179719da9274504ae06ba111c15ad32 "$archive" | sha256sum -c)
    tar -C "$scratch" -xzf "$scratch/$archive" php
fi
if [[ "$composer" == "$scratch/composer.phar" && ! -f "$composer" ]]; then
    curl -fsSLo "$composer" https://getcomposer.org/download/2.9.5/composer.phar
    printf '%s  %s\n' c86ce603fe836bf0861a38c93ac566c8f1e69ac44b2445d9b7a6a17ea2e9972a "$composer" | sha256sum -c
fi
COMPOSER_HOME="$scratch/composer-home" "$php" "$composer" --working-dir=oracle install \
    --no-interaction --no-plugins --no-progress --no-scripts --prefer-dist
