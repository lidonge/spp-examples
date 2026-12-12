# Paths used by the scripts; override any of them before sourcing.
export JAVA_HOME=${JAVA_HOME:?set JAVA_HOME to a JDK 25}
export SOLIDUS_SRC=${SOLIDUS_SRC:-$PWD/.upstream/solidus}   # pinned Solidus source (tools/fetch-upstream.sh)
export RUBY=${RUBY:-ruby}                                   # Ruby 3.3 with the gems monetize, money, activesupport, bigdecimal
