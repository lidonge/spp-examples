#!/bin/bash
# spp/loan.spp = decls + accepted fragments + scenarios
cd "$(dirname "$0")/.."
{ cat parts/decls.spp; for f in frag/*.spp; do echo; cat $f; done; echo; cat parts/scenarios.spp; } > spp/loan.spp
