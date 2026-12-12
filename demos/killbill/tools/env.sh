# Paths used by the oracle scripts; override any of them before sourcing.
export JAVA_HOME=${JAVA_HOME:?set JAVA_HOME to a JDK 25}
export KB_SRC=${KB_SRC:-$PWD/.upstream/killbill}   # pinned Kill Bill source (tools/fetch-upstream.sh)
export KB_JARS=${KB_JARS:-$PWD/.upstream/jars}     # api/commons/plugin-api jars (tools/build-oracle.sh)
