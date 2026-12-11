# Shared settings: JDK 25, the S++ Basic CLI jar and a Maven repository with h2, mybatis and jakarta. UPSTREAM_DIR = pinned exchange-core checkout.
: ${JAVA_HOME:?set JAVA_HOME to a JDK 25}
: ${BASIC_CLI_JAR:?set BASIC_CLI_JAR to the S++ Basic CLI jar}
: ${SDK_M2:?set SDK_M2 to a Maven repository with h2, mybatis, jakarta and swagger-annotations}
export UPSTREAM_DIR=${UPSTREAM_DIR:-$HOME/.cache/exchange-core-upstream}
export PATH=$JAVA_HOME/bin:$PATH
