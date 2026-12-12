# Paths used by the oracle scripts; override any of them before sourcing.
export JAVA_HOME=${JAVA_HOME:?set JAVA_HOME to a JDK 25}
export FINERACT_SRC=${FINERACT_SRC:-$PWD/.upstream/fineract}      # pinned Fineract source (tools/fetch-upstream.sh)
export FINERACT_WORK=${FINERACT_WORK:-$PWD/.scratch/oracle-work}  # Gradle, dependency cache and class path of the oracle build
export FINERACT_CP=${FINERACT_CP:-$FINERACT_WORK/cp.txt}          # written by tools/build-oracle.sh
