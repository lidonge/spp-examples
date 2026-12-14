#!/usr/bin/env bash
# Throughput of one demo's representative business scenario on PostgreSQL, single JVM, single caller.
#   tools/perf/run-demo-pg.sh <demo>        demos: see "list" (database demos first, then the calculation demos killbill medusa hyperswitch solidus fineract eshop ofbiz-bom)
#   tools/perf/run-demo-pg.sh list
# Generated code only (the demo's S++ is read, never changed; only the connection lines of a demo's .phy are pointed
# at PostgreSQL in a scratch copy, as the maven demos do through their own system properties). H2 is not on the run classpath.
#
# Required environment
#   JAVA_HOME   JDK 25
#   BASIC_DIR   spp-basic checkout, already built:  mvn -Pbasic install -DskipTests   (into the maven repository M2)
# Optional
#   M2          maven repository holding the installed SDK and the PostgreSQL JDBC driver (default ~/.m2/repository)
#   PG_HOST PG_PORT PG_USER PG_PASSWORD   (default 127.0.0.1 5432 perf perf); the user must be allowed to create databases
#               With PG_DOCKER set and PG_HOST unset the container's own address is used when reachable (no docker proxy); PG_HOST=127.0.0.1 forces the proxy
#   PG_DOCKER   name of a postgres docker container: administration (drop/create database) runs through docker exec psql
#               instead of a local psql
#   NS_ORACLE   formance only: path of a built demos/formance oracle/ns-oracle (Go numscript parser, Linux x86-64)
#   LABEL       result folder label, default: short sha of BASIC_DIR
#   WORK        scratch folder (default <repo>/.perf-work)    RESULTS  result folder (default <repo>/perf-results)
#   JVM_OPTS    default "-Xms2g -Xmx2g"       PERF_CPUS  taskset cpu list for the JVM (default: none)
#   WARM_SECS (15) PASS_SECS (10) PASSES (5)   see tools/perf/DemoBench.java
# Output: $RESULTS/$LABEL/<demo>.tsv  (provenance lines start with #, RESULT lines per pass); summary: tools/perf/summarize.py
set -euo pipefail
REPO=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
PERF=$REPO/tools/perf
DEMOS="bank-deposit petstore carddemo exchange-core formance killbill medusa hyperswitch solidus fineract eshop ofbiz-bom"
DEMO=${1:-}
if [[ -z $DEMO || $DEMO == list ]]; then printf '%s\n' $DEMOS; exit 0; fi
[[ " $DEMOS " == *" $DEMO "* ]] || { echo "unknown demo '$DEMO' (one of: $DEMOS)" >&2; exit 2; }
: "${JAVA_HOME:?set JAVA_HOME to a JDK 25}" "${BASIC_DIR:?set BASIC_DIR to a built spp-basic checkout}"
BASIC_DIR=$(cd -- "$BASIC_DIR" && pwd)
[[ -f $BASIC_DIR/generator/pom.xml ]] || { echo "BASIC_DIR $BASIC_DIR is not an spp-basic checkout" >&2; exit 2; }
M2=${M2:-$HOME/.m2/repository}
CLI=$BASIC_DIR/sdk-tools/basic-cli/target/spp-basic-cli-1.0-SNAPSHOT.jar
[[ -f $CLI ]] || { echo "missing $CLI: build spp-basic first (mvn -Pbasic install -DskipTests)" >&2; exit 2; }
PGJAR=$(ls "$M2"/org/postgresql/postgresql/*/postgresql-*.jar 2>/dev/null | grep -v sources | sort -V | tail -1 || true)
[[ -n $PGJAR ]] || { echo "no PostgreSQL JDBC driver under $M2/org/postgresql/postgresql" >&2; exit 2; }
export PATH=$JAVA_HOME/bin:$PATH
PG_USER=${PG_USER:-perf}; PG_PASSWORD=${PG_PASSWORD:-perf}
# PG_HOST unset and PG_DOCKER set: connect to the container's own address (port PG_CONTAINER_PORT, default 5432) when it is reachable from here
# (Linux). That skips the docker port proxy on 127.0.0.1, which adds a hop to every statement. Otherwise (or when PG_HOST is set) PG_HOST:PG_PORT.
if [[ -z ${PG_HOST:-} && -n ${PG_DOCKER:-} ]]; then
  cip=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}} {{end}}' "$PG_DOCKER" 2>/dev/null | awk '{print $1}' || true)
  if [[ -n $cip ]] && timeout 2 bash -c "exec 3<>/dev/tcp/$cip/${PG_CONTAINER_PORT:-5432}" 2>/dev/null; then PG_HOST=$cip; PG_PORT=${PG_CONTAINER_PORT:-5432}; echo "# PG_HOST: container address $PG_HOST:$PG_PORT (no docker proxy)" >&2; fi
fi
PG_HOST=${PG_HOST:-127.0.0.1}; PG_PORT=${PG_PORT:-5432}
LABEL=${LABEL:-$(git -C "$BASIC_DIR" rev-parse --short=8 HEAD)}
WORK=${WORK:-$REPO/.perf-work}/$LABEL/$DEMO; RESULTS=${RESULTS:-$REPO/perf-results}/$LABEL
JVM_OPTS=${JVM_OPTS:--Xms2g -Xmx2g}
mkdir -p "$WORK" "$RESULTS"
DB=perf_${DEMO//-/_}
export PG_URL="jdbc:postgresql://$PG_HOST:$PG_PORT/$DB?user=$PG_USER&password=$PG_PASSWORD"
SEDURL=${PG_URL//&/\\&}

psql_admin() {  # psql_admin <db> <sql>...
  local db=$1; shift; local args=(); for s in "$@"; do args+=(-c "$s"); done
  if [[ -n ${PG_DOCKER:-} ]]; then docker exec -e PGPASSWORD="$PG_PASSWORD" "$PG_DOCKER" psql -q -U "$PG_USER" -d "$db" -v ON_ERROR_STOP=1 ${PSQL_X:-} "${args[@]}"
  else PGPASSWORD=$PG_PASSWORD psql -q -h "$PG_HOST" -p "$PG_PORT" -U "$PG_USER" -d "$db" -v ON_ERROR_STOP=1 ${PSQL_X:-} "${args[@]}"; fi
}
psql_admin postgres "drop database if exists $DB" "create database $DB"   # a fresh database for every run

# ---- build helpers ---------------------------------------------------------------------------------------------
COMMON_JARS=(jakarta/annotation/jakarta.annotation-api/2.1.1/jakarta.annotation-api-2.1.1.jar
  jakarta/validation/jakarta.validation-api/3.0.2/jakarta.validation-api-3.0.2.jar
  io/swagger/core/v3/swagger-annotations/2.2.17/swagger-annotations-2.2.17.jar
  org/openapitools/jackson-databind-nullable/0.2.6/jackson-databind-nullable-0.2.6.jar
  org/mybatis/mybatis/3.5.15/mybatis-3.5.15.jar)
cli_classpath() { local cp=$CLI:$PGJAR j; for j in "${COMMON_JARS[@]}"; do cp=$cp:$M2/$j; done; echo "$cp"; }

# gen_build <source dir> <package> <environment> <extra java files...>: scratch copy with PHY pointed at PostgreSQL,
# generate, compile generated code plus the harness and driver; sets $CP (run classpath).
gen_build() {
  local src=$1 pkg=$2 env=$3; shift 3
  local s=$WORK/src g=$WORK/gen; rm -rf "$s" "$g"; mkdir -p "$s"
  cp -r "$src"/. "$s"/
  while IFS= read -r -d '' f; do
    sed -i -E "s#\"[^\"]*jdbc:h2:[^\"]*\"#\"$SEDURL\"#g; s#org\.h2\.Driver#org.postgresql.Driver#g" "$f"
  done < <(find "$s" -name '*.phy' -print0)
  if grep -rl 'jdbc:h2' "$s" --include='*.phy' >/dev/null 2>&1; then echo "an H2 URL is left in the PHY copy" >&2; exit 1; fi
  java -Djava.io.tmpdir="$WORK" -jar "$CLI" generate --source "$s" --output "$g" --package "$pkg" --environment "$env" > "$WORK/generate.log" 2>&1 \
    || { grep -iE "error" "$WORK/generate.log" | head -20; tail -5 "$WORK/generate.log"; exit 1; }
  mkdir -p "$g/classes"
  find "$g/src/main/java/${pkg//.//}" -name '*.java' ! -name ApiUtil.java ! -name '*Api.java' ! -name '*ApiController.java' > "$g/sources"
  printf '%s\n' "$PERF/DemoBench.java" "$@" >> "$g/sources"
  javac -nowarn -cp "$(cli_classpath)" -d "$g/classes" @"$g/sources" > "$WORK/javac.log" 2>&1 || { tail -30 "$WORK/javac.log"; exit 1; }
  CP="$g/classes:$g/src/main/resources:$(cli_classpath)"
}

# maven_build <module artifact> <module dir> <test fixture java files...>: build the demo module (generated code, main classes only) in a
# scratch copy of the repository, then compile the named test fixtures (input builders and the invocation helper of the demo's
# own tests) together with the harness and driver. In the scratch copy the fixture's call to enableExampleFaults() (technical fault
# injection of the tests, not wanted in a throughput run, and absent from newer runtimes) is removed.
maven_build() {
  local mod=$1 dir=$2; shift 2
  local r=$WORK/repo f
  mkdir -p "$r"
  rsync -a --delete --exclude=.git --exclude=book --exclude=website --exclude=perf-results --exclude=.perf-work --exclude=target "$REPO"/ "$r"/
  ( cd "$r" && mvn -q -B -Dmaven.repo.local="$M2" -pl ":$mod" -am compile dependency:build-classpath \
      -Dmdep.outputFile="$WORK/classpath.txt" -Dmdep.includeScope=test -Dspp.environment=develop > "$WORK/mvn.log" 2>&1 ) || { tail -30 "$WORK/mvn.log"; exit 1; }
  MVN_CP="$r/$dir/target/classes:$r/$dir/src/test/resources:$(cat "$WORK/classpath.txt"):$PGJAR"
  rm -rf "$WORK/fixtures" "$WORK/bench"; mkdir -p "$WORK/fixtures" "$WORK/bench"
  local srcs=()
  for f in "$@"; do
    perl -ne 'print unless /^\s*runtime\.enableExampleFaults\(\);\s*$/' "$r/$dir/src/test/java/$f" > "$WORK/fixtures/$(basename "$f")"
    srcs+=("$WORK/fixtures/$(basename "$f")")
  done
  javac -nowarn -cp "$MVN_CP" -d "$WORK/bench" "$PERF/DemoBench.java" "${srcs[@]}" "$PERF/demos/$DEMO"/*.java > "$WORK/javac.log" 2>&1 || { tail -30 "$WORK/javac.log"; exit 1; }
  CP="$WORK/bench:$MVN_CP"
}

# ---- per demo ----------------------------------------------------------------------------------------------------
JARGS=()
case $DEMO in
  bank-deposit)
    maven_build bank-deposit-demo demos/bank-deposit com/servpp/bankdepositdemo/BankDepositTestSupport.java com/servpp/bankdepositdemo/BankDepositTransactionTest.java
    MAIN=com.servpp.bankdepositdemo.BankDepositPerf
    JARGS=(-Dspp.environment=develop -Dspp.application=bankDeposit "-Dspp.bankdeposit.datasource-url=$PG_URL" "-Dspp.bankdeposit.testing.ledger-url=$PG_URL") ;;
  petstore)
    maven_build petstore-demo demos/petstore com/servpp/petdemo/PetstoreTestSupport.java
    MAIN=com.servpp.petdemo.PetstorePerf
    JARGS=(-Dspp.environment=develop "-Dspp.petstore.datasource-url=$PG_URL") ;;
  carddemo)
    gen_build "$REPO/demos/carddemo/spp" demo.carddemo testing "$PERF/demos/carddemo/CardDemoPerf.java"
    MAIN=CardDemoPerf ;;
  exchange-core)
    gen_build "$REPO/demos/exchange-core/spp" demo.xcore develop "$REPO/demos/exchange-core/tools/runner/XRunner.java" "$PERF/demos/exchange-core/XPerf.java"
    MAIN=XPerf ;;
  formance)
    mkdir -p "$WORK/merged"; rm -rf "$WORK/merged"/*
    cp "$REPO/demos/formance/spp/ledger.spp" "$WORK/merged"/
    cp "$REPO/demos/formance/session/src"/*.spp "$REPO/demos/formance/session/src"/*.app "$REPO/demos/formance/session/src"/*.phy "$WORK/merged"/
    rm -rf "$WORK/demo"; mkdir -p "$WORK/demo"; cp -r "$REPO/demos/formance"/. "$WORK/demo"/
    # the recorded sessions are Numscript text: the pinned Go parser (the demo's oracle driver, no ledger server involved) turns them into
    # the engine's request. NS_ORACLE = a built oracle/ns-oracle binary (Linux x86-64); otherwise tools/build-oracle.sh builds it (needs Go and network).
    mkdir -p "$WORK/demo/oracle"
    if [[ -n ${NS_ORACLE:-} ]]; then cp "$NS_ORACLE" "$WORK/demo/oracle/ns-oracle"
    else ( cd "$WORK/demo" && tools/build-oracle.sh > "$WORK/oracle-build.log" 2>&1 ) || { tail "$WORK/oracle-build.log"; echo "formance needs NS_ORACLE=<ns-oracle binary> or Go for tools/build-oracle.sh" >&2; exit 1; }; fi
    ( cd "$WORK/demo" && mkdir -p .scratch && gunzip -kf cases/sessions.jsonl.gz expected/sessions.jsonl.gz && python3 tools/session_cases.py sessions > "$WORK/cases.log" 2>&1 ) || { tail "$WORK/cases.log"; exit 1; }
    gen_build "$WORK/merged" demo.ledger testing "$PERF/demos/formance/FormancePerf.java"
    CP="$CP:$REPO/demos/formance/session/src"   # mappers/ledger.xml (aggregate SQL of the APP) is read from the classpath
    MAIN=FormancePerf; PROG_ARGS=("$WORK/demo/.scratch/sess-in.jsonl") ;;
  killbill|medusa|hyperswitch|solidus|fineract|eshop|ofbiz-bom)
    # calculation demos: the hot path is one generated calculation scenario over the demo's recorded case grid; no table is touched
    case $DEMO in
      killbill)    dom=billing;  app=billingApp;  adapter=kb_cases.py;      jt=javatime;;
      medusa)      dom=medusa;   app=medusaApp;   adapter=medusa_cases.py;  jt=plain;;
      hyperswitch) dom=payments; app=paymentsApp; adapter=hs_cases.py;      jt=plain;;
      solidus)     dom=solidus;  app=solidusApp;  adapter=solidus_cases.py; jt=plain;;
      fineract)    dom=loan;     app=loanApp;     adapter=fineract_cases.py; jt=javatime;;
      eshop)       dom=ordering; app=orderingApp; adapter=es_cases.py;      jt=plain;;
      ofbiz-bom)   dom=bom;      app=bomApp;      adapter=bom_cases.py;     jt=javatime;;
    esac
    rm -rf "$WORK/demo"; mkdir -p "$WORK/demo"; cp -r "$REPO/demos/$DEMO"/. "$WORK/demo"/
    ( cd "$WORK/demo" && mkdir -p .scratch && { [[ ! -x tools/unpack.sh ]] || tools/unpack.sh; } && python3 "tools/$adapter" grid > "$WORK/cases.log" 2>&1 ) || { tail "$WORK/cases.log"; exit 1; }
    gen_build "$REPO/demos/$DEMO/spp" demo.$dom testing "$PERF/CasesPerf.java"
    MAIN=CasesPerf; PROG_ARGS=("$DEMO" "$dom" "demo.$dom.$dom.model" "$app" "$WORK/demo/.scratch/cases.jsonl" "$jt") ;;
esac

# ---- run -------------------------------------------------------------------------------------------------------
OUT=$RESULTS/$DEMO.tsv
{
  echo "# demo=$DEMO date=$(date -Is) host=$(hostname)"
  echo "# basic=$LABEL $(git -C "$BASIC_DIR" log -1 --format='%H %s' | cut -c1-100)"
  echo "# examples=$(git -C "$REPO" rev-parse --short=8 HEAD 2>/dev/null || echo unknown) java=$(java -version 2>&1 | head -1) jvm_opts=$JVM_OPTS"
  echo "# cpu=$(grep -m1 'model name' /proc/cpuinfo 2>/dev/null | cut -d: -f2 | xargs) cores=$(nproc 2>/dev/null) pin=${PERF_CPUS:-none}"
  echo "# postgres=$(PSQL_X=-tA psql_admin postgres 'show server_version' 2>/dev/null | head -1) driver=$(basename "$PGJAR") synchronous_commit=$(PSQL_X=-tA psql_admin postgres 'show synchronous_commit' 2>/dev/null | head -1)"
} > "$OUT"
PIN=(); [[ -n ${PERF_CPUS:-} ]] && PIN=(taskset -c "$PERF_CPUS")
set +e
"${PIN[@]}" java $JVM_OPTS -Djava.io.tmpdir="$WORK" "${JARGS[@]}" -cp "$CP" "$MAIN" "${PROG_ARGS[@]:-}" > "$WORK/run.out" 2> "$WORK/run.err"
rc=$?
set -e
grep -E '^(RESULT|VERIFY|NOTE|LAT)' "$WORK/run.out" >> "$OUT" || true
grep -E "FIRST_FAILURE|CAUSE|calibrated" "$WORK/run.err" | head -8 | sed 's/^/# /' >> "$OUT" || true
echo "# exit=$rc" >> "$OUT"
cat "$OUT" | grep -v '^#' || true
[[ $rc == 0 ]] || { echo "run failed or flagged (exit $rc); see $WORK/run.err and $OUT" >&2; exit $rc; }
