#!/bin/bash
# Fetch the pinned Kill Bill source (Apache-2.0) into $KB_SRC, and the killbill-api 0.55.1 sources (Apache-2.0) next to it
# (used only by the line count, tools/loc-slice.txt). Neither is stored in this repository.
set -e
cd "$(dirname "$0")/.."
COMMIT=66ad03152702c821b36693c3c92d06f3947618ca
DEST=${1:-${KB_SRC:-$PWD/.upstream/killbill}}
if [ ! -f "$DEST/.commit" ] || [ "$(cat "$DEST/.commit")" != $COMMIT ]; then
  mkdir -p "$DEST"
  curl -fsSL "${KB_URL:-https://github.com/killbill/killbill/archive/$COMMIT.tar.gz}" | tar xz -C "$DEST" --strip-components=1
  echo $COMMIT > "$DEST/.commit"
fi
API=$(dirname "$DEST")/killbill-api
if [ ! -f "$API/.version" ]; then
  mkdir -p "$API"
  curl -fsSL -o "$API.jar" "${MAVEN_MIRROR:-https://repo1.maven.org/maven2}/org/kill-bill/billing/killbill-api/0.55.1/killbill-api-0.55.1-sources.jar"
  python3 -c 'import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' "$API.jar" "$API"
  rm "$API.jar"; echo 0.55.1 > "$API/.version"
fi
