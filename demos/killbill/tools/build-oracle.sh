#!/bin/bash
# One-time: fetch the jars the generator closure needs (MAVEN_MIRROR, default Maven Central; versions from killbill-oss-parent 0.147.21:
# killbill-api 0.55.1, killbill-plugin-api 0.28.1 (group org.kill-bill.billing.plugin), killbill-platform 0.42.2, killbill-commons 0.27.2, joda-time 2.12.7),
# then compile the closure of FixedAndRecurringInvoiceItemGenerator straight from source (no Maven build, no server, no database) plus the driver.
set -e
cd "$(dirname "$0")/.."; ROOT=$PWD
tools/fetch-upstream.sh; source tools/env.sh
M=${MAVEN_MIRROR:-https://repo1.maven.org/maven2}; mkdir -p $KB_JARS; cd $KB_JARS
g(){ [ -s $(basename $1) ] || curl -fsS -m 300 -O $M/$1; }
g org/kill-bill/billing/killbill-api/0.55.1/killbill-api-0.55.1.jar
for a in killbill-plugin-api-catalog killbill-plugin-api-invoice killbill-plugin-api-payment killbill-plugin-api-notification killbill-plugin-api-control killbill-plugin-api-currency killbill-plugin-api-entitlement; do g org/kill-bill/billing/plugin/$a/0.28.1/$a-0.28.1.jar; done
g org/kill-bill/billing/killbill-platform-api/0.42.2/killbill-platform-api-0.42.2.jar
g org/kill-bill/billing/killbill-platform-osgi-api/0.42.2/killbill-platform-osgi-api-0.42.2.jar
for a in killbill-utils killbill-clock killbill-queue killbill-concurrent killbill-metrics-api killbill-jdbi killbill-locker killbill-config-magic; do g org/kill-bill/commons/$a/0.27.2/$a-0.27.2.jar; done
g org/skife/config/config-magic/0.22/config-magic-0.22.jar
g joda-time/joda-time/2.12.7/joda-time-2.12.7.jar; g org/joda/joda-money/1.0.4/joda-money-1.0.4.jar; g org/slf4j/slf4j-api/2.0.13/slf4j-api-2.0.13.jar
g jakarta/inject/jakarta.inject-api/2.0.1/jakarta.inject-api-2.0.1.jar; g jakarta/annotation/jakarta.annotation-api/2.1.1/jakarta.annotation-api-2.1.1.jar
g com/google/code/findbugs/jsr305/3.0.2/jsr305-3.0.2.jar; g com/google/guava/guava/33.2.1-jre/guava-33.2.1-jre.jar
for a in jackson-databind jackson-core jackson-annotations; do g com/fasterxml/jackson/core/$a/2.17.2/$a-2.17.2.jar; done
g com/fasterxml/jackson/datatype/jackson-datatype-joda/2.17.2/jackson-datatype-joda-2.17.2.jar; g com/fasterxml/jackson/dataformat/jackson-dataformat-smile/2.17.2/jackson-dataformat-smile-2.17.2.jar
cd $KB_SRC; SP=$(ls -d */src/main/java | grep -v -E "jaxrs|profiles" | tr "\n" ":"); CP=$(ls $KB_JARS/*.jar | tr "\n" ":")
G=invoice/src/main/java/org/killbill/billing/invoice/generator
rm -rf $ROOT/oracle/build; mkdir -p $ROOT/oracle/build
$JAVA_HOME/bin/javac -proc:none -nowarn -cp "$CP" -sourcepath "$SP" -d $ROOT/oracle/build $G/FixedAndRecurringInvoiceItemGenerator.java $G/BillingIntervalDetail.java
cd $ROOT; $JAVA_HOME/bin/javac -cp "oracle/build:$CP" -d oracle/driver oracle/driver/Oracle.java
