#!/usr/bin/env bash
# Build and test every published demo and code sample of this repository against one S++ Community CLI jar.
# Exit status: 0 when every selected check passes, 1 otherwise (a missing prerequisite counts as a failure).
#
# Usage: tools/check-demos.sh --cli /path/to/spp-basic-cli-1.0-SNAPSHOT.jar [options]
#   --m2 DIR       Maven repository holding the installed S++ SDK (and QService jars for opex-exchange); default ~/.m2/repository
#   --sdk DIR      spp-basic checkout the CLI was built from (root pom for the website samples, test fixtures for the book);
#                  default: derived from the jar path (<sdk>/sdk-tools/basic-cli/target/...)
#   --only a,b     run only these checks          --skip a,b   leave these checks out
#   --full         also run the long or networked checks (exchange-core grid, CardDemo and GENAPP web builds)
#   --jobs N       checks run in parallel (default 4)
#   --logs DIR     log directory (default ./.check-demos)
#   --list         print the check names and exit
# Needs JDK 25 (JAVA_HOME), Maven 3.9, Python 3.10+, Git and network access the first time a difftest oracle is fetched
# (oracles are cached in each demo's .scratch/). Some oracles need more: ORACLE_PYTHON (a Python with QuantLib 1.44,
# quantlib-bonds), a python3.12 on PATH (tariff-core), Go 1.27+ on PATH (tania-core, formance sessions), docker
# (sylius-promotion), PHP comes from the cbox-tax fetch. NODE_BIN may name a Node 22 bin directory.
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cli="" m2="${HOME}/.m2/repository" sdk="" only="" skip="" full=0 jobs=4 logs="$PWD/.check-demos" list=0
while [[ $# -gt 0 ]]; do
    case "$1" in
        --cli) cli="$2"; shift 2 ;;
        --m2) m2="$2"; shift 2 ;;
        --sdk) sdk="$2"; shift 2 ;;
        --only) only=",$2,"; shift 2 ;;
        --skip) skip=",$2,"; shift 2 ;;
        --full) full=1; shift ;;
        --jobs) jobs="$2"; shift 2 ;;
        --logs) logs="$2"; shift 2 ;;
        --list) list=1; shift ;;
        -h|--help) sed -n '2,19p' "$0"; exit 0 ;;
        *) echo "unknown option $1" >&2; exit 2 ;;
    esac
done

# Oracle-backed difftests whose tools/test-spp.sh runs the original live.
ORACLE_DEMOS=(bed-allocation cbox-tax claimpilot flight-crew-scheduling garbage-collection kamra-pms loyaltyos micronaut-insurance
              openboxes-stock py3dbp-packing quantlib-bonds school-timetabling tania-core tariff-core traccar-events)
CHECKS=(maven-demos tutorial-30min website-samples website-tutorial book-snippets carddemo genapp medusa exchange-core opex-exchange
        eshop fineract formance hyperswitch killbill ofbiz-bom solidus sylius-promotion "${ORACLE_DEMOS[@]}" repros)
if [[ $list == 1 ]]; then printf '%s\n' "${CHECKS[@]}"; exit 0; fi

[[ -r "$cli" ]] || { echo "--cli: not a readable jar: $cli" >&2; exit 2; }
cli="$(realpath "$cli")"; m2="$(realpath -m "$m2")"
[[ -n "$sdk" ]] || sdk="$(realpath -m "$(dirname "$cli")/../../..")"
: "${JAVA_HOME:?set JAVA_HOME to a JDK 25}"
export JAVA_HOME BASIC_CLI_JAR="$cli" SDK_M2="$m2" CARDEMO_SDK_M2="$m2" GENAPP_SDK_M2="$m2" SPP_M2="$m2" MAVEN_REPO="$m2"
export MAVEN_ARGS="-Dmaven.repo.local=$m2" PATH="$JAVA_HOME/bin:${NODE_BIN:+$NODE_BIN:}$PATH"
mkdir -p "$logs"; logs="$(realpath "$logs")"; rm -f "$logs"/*.status
D="$here/demos"

# Prepare a live oracle once: fetch the pinned upstream and build it when its build output is missing.
oracle() {
    local d="$1"
    [[ -f "$D/$d/.scratch/.oracle-ready" ]] && return 0
    (cd "$D/$d" && bash tools/fetch-upstream.sh && { [[ ! -f tools/build-oracle.sh ]] || bash tools/build-oracle.sh; }) || return 1
    touch "$D/$d/.scratch/.oracle-ready"
}

check_maven-demos() { cd "$here" && mvn -B -q -Dmaven.repo.local="$m2" test; }

check_tutorial-30min() {
    cd "$here/examples/tutorial-30min" && rm -rf target && java -jar "$cli" check --source src --environment develop \
        && java -jar "$cli" build --target spring-mybatis --source src --tests tests --environment develop --out target/wallet \
        && mvn -B -q -f target/wallet/pom.xml -Dmaven.repo.local="$m2" test && rm -rf target
}

# The custom-services sample inherits the SDK root pom: run it inside a scratch tree that holds that pom.
check_website-samples() {
    [[ -f "$sdk/pom.xml" ]] || { echo "no SDK checkout at $sdk (use --sdk)"; return 1; }
    local w; w="$(mktemp -d "$logs/samples.XXXXXX")"
    mkdir -p "$w/sdk-tools/samples" && cp "$sdk/pom.xml" "$w/" \
        && cp -r "$here/website/manuals/inputs/sdk-tools/samples/custom-services" "$w/sdk-tools/samples/" \
        && (cd "$w/sdk-tools/samples/custom-services" && mvn -B -Dmaven.repo.local="$m2" test) && rm -rf "$w"
}

check_website-tutorial() {
    local s="$here/website/manuals/inputs/sdk-tools/samples/tutorial" w; w="$(mktemp -d "$logs/tutorial.XXXXXX")"
    java -jar "$cli" check --source "$s/src/main/spp" \
        && java -jar "$cli" generate --source "$s/src/main/spp" --output "$w/gen" --package example.generated \
        && (cd "$w/gen" && mvn -B -q -Dmaven.repo.local="$m2" verify \
            && mvn -B -q -Dmaven.repo.local="$m2" dependency:build-classpath -Dmdep.outputFile=target/runtime-classpath.txt \
            && mvn -B -q -Dmaven.repo.local="$m2" dependency:copy -Dartifact=com.h2database:h2:2.2.224 -DoutputDirectory=target/tutorial-lib \
            && java -cp "target/classes:target/tutorial-lib/*:$(cat target/runtime-classpath.txt)" "$s/VerifyTutorial.java" | tee "$w/out" \
            && grep -q '^BUSINESS PASS preview' "$w/out") && rm -rf "$w"
}

check_book-snippets() {
    local roots=() d s
    for d in "$D"/*/; do for s in spp src/main/spp src qsvc; do [[ -d "$d$s" ]] && roots+=(--excerpt-root "$d$s"); done; done
    cd "$here" && python3 tools/check_book_snippets.py --jar "$cli" --basic-root "$sdk" "${roots[@]}"
}

check_carddemo() {
    cd "$D/carddemo" && tools/build-spp.sh && tools/run-spptest.sh tests/spptest || return 1
    if [[ $full == 1 ]]; then
        local u="${CARDDEMO_UPSTREAM:-$D/carddemo/.pilot-scratch/upstream}"
        [[ -d "$u/.git" ]] || git clone -q https://github.com/aws-samples/aws-mainframe-modernization-carddemo "$u" || return 1
        (cd "$D/carddemo" && UPSTREAM_DIR="$u" web/build-demo.sh "$D/carddemo/.pilot-scratch/web-out") || return 1
        smoke_carddemo_web "$D/carddemo/.pilot-scratch/web-out" || return 1
    fi
}

# Start the built CardDemo server on a free port and sign on once: the build alone does not run the
# server's start-up checks (source map, classpath resources).
smoke_carddemo_web() {
    local out="$1" port pid base sid rc=1 i
    port="$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')"
    PORT="$port" "$out/start.sh" > "$logs/carddemo-web.log" 2>&1 &
    pid=$!
    base="http://127.0.0.1:$port/demo/carddemo/api"
    for i in $(seq 60); do curl -fs -o /dev/null "http://127.0.0.1:$port/demo/carddemo/" && break; kill -0 "$pid" 2>/dev/null || break; sleep 1; done
    sid="$(curl -fs -X POST "$base/session" -H 'Content-Type: application/json' -d '{}' | python3 -c 'import sys, json; print(json.load(sys.stdin)["session"])' 2>/dev/null)"
    if [[ -n "$sid" ]] && curl -fs -X POST "$base/op/signon" -H 'Content-Type: application/json' -H "X-Demo-Session: $sid" \
            -d '{"userId":"USER0001","password":"PASSWORD"}' | grep -q '"outcome":"Authenticated"'; then
        rc=0
    else
        echo "CardDemo web smoke failed; server log: $logs/carddemo-web.log" >&2
    fi
    kill "$pid" 2>/dev/null; wait "$pid" 2>/dev/null
    return $rc
}

check_genapp() {
    local t; t="$(mktemp -d "$logs/genapp.XXXXXX")"
    (cd "$D/genapp" && TMPDIR="$t" tests/run-spptest.sh) || return 1
    rm -rf "$t"
    if [[ $full == 1 ]]; then
        local u="${GENAPP_UPSTREAM:-$D/genapp/.scratch/upstream}"
        [[ -d "$u/.git" ]] || git clone -q https://github.com/cicsdev/cics-genapp "$u" || return 1
        (cd "$D/genapp" && UPSTREAM_DIR="$u" web/build-demo.sh "$D/genapp/.scratch/web-out")
    fi
}

check_medusa() {
    cd "$D/medusa" && tools/build-spp.sh && python3 tools/medusa_cases.py grid \
        && python3 tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl && tools/run-spptest.sh
}

check_exchange-core() {
    cd "$D/exchange-core" && tools/build-spp.sh || return 1
    local sets=(smoke) n; [[ $full == 1 ]] && sets+=(grid)
    for n in "${sets[@]}"; do
        zcat "cases/$n.jsonl.gz" > ".scratch/$n.jsonl" && zcat "expected/$n.jsonl.gz" > ".scratch/$n.exp.jsonl" \
            && tools/run-spp.sh ".scratch/$n.jsonl" ".scratch/$n.out.jsonl" \
            && python3 tools/difftest.py ".scratch/$n.exp.jsonl" ".scratch/$n.out.jsonl" || return 1
    done
}

# QService-hosted web demo: build it, then run the custody rules and resting orders through the generated scenarios
# (web/tests/CustodyRules.java). OPEX_EXPECT_FILLS=1 adds an order that fills; that path needs a QService core whose
# hosted push accepts the demo layer's receipt writes.
check_opex-exchange() {
    local out="$logs/opex-exchange-out"
    cd "$D/opex-exchange" && web/build-demo.sh "$out" || return 1
    mkdir -p "$out/test-classes" && "$JAVA_HOME/bin/javac" -nowarn -proc:none -cp "$out/lib/*" -d "$out/test-classes" web/tests/CustodyRules.java \
        && (cd "$out" && java -cp "test-classes:lib/*" demo.opexweb.CustodyRules ${OPEX_EXPECT_FILLS:+--fills}) && rm -rf "$out"
}

check_eshop() {
    cd "$D/eshop" && tools/unpack.sh && tools/assemble.sh && tools/build-spp.sh && python3 tools/es_cases.py grid \
        && python3 tools/difftest.py --domain ordering --models demo.ordering.ordering.model --app orderingApp \
            --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl
}
check_fineract() {
    cd "$D/fineract" && tools/assemble.sh && tools/build-spp.sh && python3 tools/fineract_cases.py grid \
        && python3 tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl
}
check_formance() {
    cd "$D/formance" && export UPSTREAM_DIR="$D/formance/.scratch/upstream" && oracle formance \
        && gunzip -kf cases/*.gz expected/*.gz && tools/build-spp.sh && python3 tools/ledger_cases.py grid \
        && tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl || return 1
    local n out
    for n in sessions sessions-b; do
        out=$(tools/run-sessions.sh "$n" 2>&1); echo "$out"
        grep -q ' diffs 0 .* quantum_diffs 0 conservation_breaks 0' <<< "$out" || return 1
    done
    out=$(tools/run-quantum.sh grid 2>&1); echo "$out"; rm -f evidence-quantum.txt
    grep -q '^failed 0$' <<< "$out"
}
check_hyperswitch() { cd "$D/hyperswitch" && tools/assemble.sh && tools/build-spp.sh && python3 tools/hs_cases.py grid && python3 tools/difftest.py; }
check_killbill() {
    cd "$D/killbill" && tools/assemble.sh && tools/build-spp.sh && python3 tools/kb_cases.py grid \
        && python3 tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl
}
check_ofbiz-bom() {
    cd "$D/ofbiz-bom" && tools/unpack.sh && tools/assemble.sh && tools/build-spp.sh && python3 tools/bom_cases.py grid \
        && python3 tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl --classified .scratch/classified.txt
}
check_solidus() {
    cd "$D/solidus" && tools/assemble.sh && tools/build-spp.sh && python3 tools/solidus_cases.py grid \
        && python3 tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl
}
# Same steps as tools/difftest-all.sh, without rewriting the committed evidence file.
check_sylius-promotion() {
    cd "$D/sylius-promotion" || return 1
    [[ -d .scratch/php/vendor ]] || tools/setup-oracle.sh || return 1
    tools/build-spp.sh && mkdir -p .scratch/cases .scratch/expected \
        && python3 tools/gen-cases.py 6000 20261207 > .scratch/cases/grid.jsonl && cp cases/hand.jsonl .scratch/cases/hand.jsonl || return 1
    local n
    for n in hand grid; do
        tools/run-oracle.sh ".scratch/cases/$n.jsonl" ".scratch/expected/$n.jsonl" && python3 tools/sylius_cases.py "$n" \
            && tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl || return 1
    done
}
oracle_demo() {
    local d="$1" u
    oracle "$d" || return 1
    cd "$D/$d" || return 1
    if [[ $d == claimpilot ]]; then
        for u in rating endorsement claim; do tools/build-spp.sh "$u" && tools/difftest.py "$u" || return 1; done
        tools/difftest.py claim --check-bounds
    else
        tools/build-spp.sh || { echo "build-spp.sh failed for $d"; return 1; }
        bash tools/test-spp.sh
    fi
}
check_repros() {
    (cd "$D/micronaut-insurance" && tools/repro.sh) || return 1
    local r
    for r in "$D"/py3dbp-packing/repro/*/; do java -jar "$cli" check --source "$r" --environment testing || return 1; done
}

selected() { [[ ( -z "$only" || "$only" == *",$1,"* ) && "$skip" != *",$1,"* ]]; }
run_one() {
    local name="$1" start rc
    start=$(date +%s)
    (
        if declare -F "check_$name" > /dev/null; then "check_$name"; else oracle_demo "$name"; fi
    ) > "$logs/$name.log" 2>&1
    rc=$?
    echo "$rc $(( $(date +%s) - start ))" > "$logs/$name.status"
}

for name in "${CHECKS[@]}"; do
    selected "$name" || continue
    while [[ $(jobs -rp | wc -l) -ge $jobs ]]; do sleep 1; done
    echo "start $name"
    run_one "$name" &
done
wait

failed=0
printf '\n%-24s %-6s %8s  %s\n' CHECK RESULT SECONDS LOG
for name in "${CHECKS[@]}"; do
    selected "$name" || continue
    read -r rc secs < "$logs/$name.status" 2> /dev/null || { rc=99; secs=0; }
    if [[ $rc == 0 ]]; then result=PASS; else result=FAIL; failed=$((failed + 1)); fi
    printf '%-24s %-6s %8s  %s\n' "$name" "$result" "$secs" "$logs/$name.log"
done
echo "CLI $cli"
[[ $failed == 0 ]] && { echo "all checks passed"; exit 0; }
echo "$failed check(s) failed"; exit 1
