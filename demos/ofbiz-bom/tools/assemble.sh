#!/bin/bash
# spp/bom.spp = decls + accepted fragments (frag/ or $FRAGDIR) + scenarios; spp/bom.app
cd "$(dirname "$0")/.."
mkdir -p spp
{ cat parts/decls.spp; for f in ${FRAGDIR:-frag}/*.spp; do echo; cat $f; done; echo; cat parts/scenarios.spp; } > spp/bom.spp
cp parts/bom.app spp/bom.app
