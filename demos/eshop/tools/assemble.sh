#!/bin/bash
# spp/ordering.spp = decls + checks + accepted fragments + scenarios
cd "$(dirname "$0")/.."
mkdir -p spp; cp parts/ordering.app spp/ordering.app
{ cat parts/decls.spp; echo; cat parts/checks.spp; for f in frag/*.spp; do echo; cat $f; done; echo; cat parts/scenarios.spp; } > spp/ordering.spp
