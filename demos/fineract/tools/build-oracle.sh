#!/bin/bash
# Build the closure of the original schedule generators with javac (lombok and mapstruct run), so that neither a Fineract server nor a Gradle build of
# the Fineract modules is needed. Gradle is used only to resolve the external jars (task printCp, tools/print-cp.init.gradle).
# Downloads: Gradle 9.9.0, the Fineract source, and its dependencies from Maven Central and the Gradle plugin portal.
# Optional mirrors (the defaults are the official sites):
#   GRADLE_URL=...gradle-9.9.0-bin.zip  MAVEN_PUBLIC_URL=<mirror of Maven Central>  GRADLE_PLUGIN_URL=<mirror of the plugin portal>  FINERACT_URL=<source tarball>
# Note: files that use org.apache.fineract.query.* (querydsl code generation) are never in the closure.
set -e
cd "$(dirname "$0")/.."; ROOT=$PWD
. tools/env.sh
tools/fetch-upstream.sh
G=$FINERACT_WORK; mkdir -p $G/gh/init.d
[ -d $G/gradle-9.9.0 ] || { curl -fsSL -o $G/g.zip "${GRADLE_URL:-https://services.gradle.org/distributions/gradle-9.9.0-bin.zip}"; unzip -q -d $G $G/g.zip; rm -f $G/g.zip; }
cp tools/print-cp.init.gradle $G/gh/init.d/cp.gradle
cd $FINERACT_SRC
if [ -n "${MAVEN_PUBLIC_URL:-}" ]; then   # point the repositories at a mirror (this edits the downloaded copy of the source only)
  PLUGIN=${GRADLE_PLUGIN_URL:-$MAVEN_PUBLIC_URL}
  for f in $(grep -rl --include=*.gradle -e "mavenCentral()" -e "gradlePluginPortal()" -e "plugins.gradle.org/m2" .); do
    sed -i -e "s#mavenCentral()#maven { url = \"$MAVEN_PUBLIC_URL\" }#" \
           -e "s#gradlePluginPortal()#maven { url = \"$PLUGIN\" }; maven { url = \"$MAVEN_PUBLIC_URL\" }#" \
           -e "s#maven { url = .https://plugins.gradle.org/m2/. }#maven { url = \"$PLUGIN\" }; maven { url = \"$MAVEN_PUBLIC_URL\" }#" $f; done
fi
export GRADLE_USER_HOME=$G/gh OUTCP=$G/cp-all.txt; : > $OUTCP
$G/gradle-9.9.0/bin/gradle --no-daemon -q -Dorg.gradle.java.installations.paths=$JAVA_HOME :fineract-core:printCp :fineract-loan:printCp :fineract-progressive-loan:printCp -x rat
# the fineract-avro-schemas, -command and -validation jars: build them once (the build stops at querydslCodegen, the jars are already produced)
$G/gradle-9.9.0/bin/gradle --no-daemon -q -Dorg.gradle.java.installations.paths=$JAVA_HOME :fineract-loan:compileJava -x rat >/dev/null 2>&1 || true
(sort -u $OUTCP | grep -v -E "sources|javadoc" | tr "\n" ":"; ls $PWD/fineract-*/build/libs/*.jar | tr "\n" ":") > $FINERACT_CP
SP=$(ls -d fineract-*/src/main/java | grep -v -E "provider|war|e2e|client|doc|testcontainers|querydsl-gradle|fineract-command|fineract-validation" | tr "\n" ":")
L=fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/loanschedule/domain
rm -rf $G/closure-out; mkdir -p $G/closure-out
$JAVA_HOME/bin/javac -proc:none -verbose -cp "$(cat $FINERACT_CP)" -sourcepath "$SP" -d $G/closure-out -nowarn -Xmaxerrs 1 \
  $L/CumulativeDecliningBalanceInterestLoanScheduleGenerator.java $L/CumulativeFlatInterestLoanScheduleGenerator.java $L/DefaultScheduledDateGenerator.java $L/DefaultPaymentPeriodsInOneYearCalculator.java 2>&1 \
  | grep "parsing started" | sed -E "s/.*(Simple|Directory)FileObject\[//; s/\]\]$//; s/:/\//; s#^$FINERACT_SRC/##" | sed -E "s#^(fineract-[a-z-]+/src/main/java)/\1/#\1/#" | sort -u > $G/clos.txt
rm -rf $G/closure-out
LOMBOK=$(find $G/gh/caches/modules-2 -name "lombok-1.18.46.jar" | head -1); MS=$(find $G/gh/caches/modules-2 -name "mapstruct-processor*.jar" | head -1)
rm -rf $ROOT/oracle/build; mkdir -p $ROOT/oracle/build
$JAVA_HOME/bin/javac -proc:full -processorpath $LOMBOK:$MS -cp "$(cat $FINERACT_CP)" -d $ROOT/oracle/build -nowarn @$G/clos.txt
cd $ROOT; $JAVA_HOME/bin/javac -cp "oracle/build:$(cat $FINERACT_CP)" -d oracle/driver oracle/driver/Oracle.java
echo "oracle built: $(find oracle/build -name "*.class" | wc -l) classes"
