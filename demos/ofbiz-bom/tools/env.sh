# Paths used by the oracle scripts; override any of them before sourcing.
export JAVA_HOME=${JAVA_HOME:?set JAVA_HOME to a JDK 25}
export OFB_SRC=${OFB_SRC:-$PWD/.upstream/ofbiz}                    # pinned OFBiz source (tools/fetch-upstream.sh)
export OFB_WORK=${OFB_WORK:-$PWD/.scratch/oracle-work}             # Gradle, dependency cache and class path of the oracle build
