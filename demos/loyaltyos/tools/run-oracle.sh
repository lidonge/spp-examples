#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 2 ]]; then
    echo "usage: tools/run-oracle.sh INPUT.jsonl OUTPUT.jsonl" >&2
    exit 2
fi
input=$(realpath "$1")
output=$(realpath -m "$2")
cd "$(dirname "$0")/.."
tools/fetch-upstream.sh
scratch=$(mktemp -d "$PWD/.scratch/oracle.XXXXXXXX")
container=
cleanup() {
    if [[ -n "$container" ]]; then docker rm -f "$container" >/dev/null; fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
cp oracle/package.json oracle/package-lock.json "$scratch/"
npm ci --prefix "$scratch" --cache "$PWD/.scratch/npm-cache" --no-audit --no-fund >&2
cp oracle/original.ts "$scratch/"
cp -a .scratch/upstream/packages/core/src "$scratch/core"
schema="$PWD/.scratch/upstream/apps/api/prisma/schema.prisma"
cp "$schema" "$scratch/schema.prisma"
docker_image=postgres:16-alpine
container=$(docker run --rm -d --cpus 4 --memory 1g --shm-size 128m \
    --tmpfs /var/lib/postgresql/data:rw,size=512m \
    -e POSTGRES_PASSWORD=fixture -p 127.0.0.1::5432 "$docker_image")
for (( attempt = 0; attempt < 60; attempt++ )); do
    if docker exec "$container" pg_isready -h 127.0.0.1 -U postgres -q; then break; fi
    sleep 1
done
binding=$(docker port "$container" 5432/tcp)
export DATABASE_URL="postgresql://postgres:fixture@$binding/postgres?connection_limit=3"
export TZ=UTC
cd "$scratch"
node_modules/.bin/prisma db push --schema schema.prisma --skip-generate >&2
node_modules/.bin/prisma generate --schema schema.prisma >&2
node_modules/.bin/tsx original.ts <"$input" >"$output.tmp"
mv "$output.tmp" "$output"
