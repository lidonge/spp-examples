#!/bin/bash
# Build the oracle: resolve the external jars of OFBiz with Gradle (all [libraries] of gradle/libs.versions.toml, versions as pinned there), then compile the closure of
# BOMTree and BOMNode straight from source with javac (no Gradle build of OFBiz, no server, no database), plus the driver.
# One jar is not resolved: activiti-juel-jakarta. org.apache.ofbiz.base.util.string.JuelConnector is replaced by the stand-in oracle/stub/.../JuelConnector.java
# (the BOM code never evaluates an expression).
# Downloads: Gradle 9.9.0, the OFBiz source, the jars. Optional mirrors (default: the official sites): GRADLE_URL=...gradle-9.9.0-bin.zip, MAVEN_PUBLIC_URL, OFB_URL.
set -e
cd "$(dirname "$0")/.."; ROOT=$PWD
. tools/env.sh
tools/fetch-upstream.sh
G=$OFB_WORK; mkdir -p $G/gr
[ -d $G/gradle-9.9.0 ] || { curl -fsSL -o $G/g.zip "${GRADLE_URL:-https://services.gradle.org/distributions/gradle-9.9.0-bin.zip}"; unzip -q -d $G $G/g.zip; rm -f $G/g.zip; }
if [ ! -s $G/gr/cp.txt ]; then
  python3 tools/libs2gradle.py $OFB_SRC/gradle/libs.versions.toml > $G/gr/build.gradle; : > $G/gr/settings.gradle
  (cd $G/gr && GRADLE_USER_HOME=$G/gh OUTCP=$G/gr/cp.txt $G/gradle-9.9.0/bin/gradle --no-daemon -q printCp)
fi
CP=$(grep -v -E "sources|javadoc" $G/gr/cp.txt | tr "\n" ":")
cd $OFB_SRC; SP=$(ls -d framework/*/src/main/java applications/*/src/main/java | tr "\n" ":")
M=applications/manufacturing/src/main/java/org/apache/ofbiz/manufacturing/bom
rm -rf $ROOT/oracle/build; mkdir -p $ROOT/oracle/build
$JAVA_HOME/bin/javac -proc:none -nowarn -cp "$CP" -sourcepath "$ROOT/oracle/stub:$SP" -d $ROOT/oracle/build $M/BOMTree.java $M/BOMNode.java
cd $ROOT; $JAVA_HOME/bin/javac -cp "oracle/build:$CP" -d oracle/driver oracle/driver/Oracle.java
echo "oracle built: $(find oracle/build -name "*.class" | wc -l) classes"
