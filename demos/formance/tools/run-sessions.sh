#!/bin/bash
# tools/run-sessions.sh [NAME]: S++ side of the session difftest (needs expected/NAME.jsonl from tools/oracle-sessions.py)
cd "$(dirname "$0")/.."; N=${1:-sessions}
tools/build-session.sh
python3 tools/session_cases.py $N
G=${GEN:-.scratch/gens}; IN=.scratch/sess-in.jsonl; [ -n "$LIMIT" ] && { head -$LIMIT $IN > .scratch/sess-in-limit.jsonl; IN=.scratch/sess-in-limit.jsonl; }
$JAVA_HOME/bin/java -cp "$(cat $G/classpath)" SessionRunner < $IN > .scratch/sess-out.jsonl 2> .scratch/sess.err
python3 tools/session_diff.py $N
