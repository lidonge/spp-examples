#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
upstream=$root/.scratch/upstream
commit=ab4cb476d35f7275834bc05b47d1324403d1823b   # v1.44
mkdir -p "$root/.scratch"
if [[ ! -d "$upstream/.git" ]]; then
    git clone https://github.com/lballabio/QuantLib.git "$upstream"
    git -C "$upstream" checkout --quiet "$commit"
fi
[[ $(git -C "$upstream" rev-parse HEAD) == "$commit" ]]
cmp "$root/oracle/UPSTREAM-LICENSE" "$upstream/LICENSE.TXT"
# the oracle is the QuantLib 1.44 Python package (pip install QuantLib==1.44, built from this release): ORACLE_PYTHON names an interpreter that has it
