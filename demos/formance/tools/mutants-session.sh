#!/bin/bash
# Mutation check of the session difftest: each mutant must produce differences (first 100 sessions).
cd "$(dirname "$0")/.."; N=${1:-sessions}
mut() { local name=$1 file=$2 from=$3 to=$4; local d=.scratch/mut-$name; rm -rf $d; cp -r session/src $d
  python3 -c "import sys;p=sys.argv[1];s=open(p).read();assert sys.argv[2] in s,sys.argv[2];open(p,\"w\").write(s.replace(sys.argv[2],sys.argv[3],1))" $d/$file "$from" "$to"
  printf "%-28s " $name; SESSION_SRC=$d GEN=.scratch/gen-mut LIMIT=100 tools/run-sessions.sh $N 2>&1 | grep "^sessions [0-9]* txs" ; }
mut self-postings-not-journaled ledger-postings.spp "        entries += {" "        if (p.source != p.destination) entries += {"
mut overdraft-ignored-in-floor  ledger-postings.spp "settlement.floor = -100000000000000000000000000000000000000000000000000;" "settlement.floor = 0;"
mut meta-filter-key-only        mappers/ledger.xml "and m.metaValue = #{volumeFilter.metaValue}" ""
mut group-any-match             mappers/ledger.xml "where g.groupPrefix is not null" "where 1 = 1"
