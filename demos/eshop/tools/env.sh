# Paths used by the scripts; override any of them before sourcing.
export JAVA_HOME=${JAVA_HOME:?set JAVA_HOME to a JDK 25}
export ES_SRC=${ES_SRC:-$PWD/.upstream/eshop}      # pinned eShop source (tools/fetch-upstream.sh)
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1   # the .NET 11 SDK (dotnet) must be on PATH, or set DOTNET_ROOT
