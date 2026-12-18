#!/usr/bin/env bash
set -u
cd "$(dirname "$0")"
PY=.venv/bin/python; [ -x "$PY" ] || PY=python3
mkdir -p out
rc=0
echo "== start $(date '+%F %T %Z')"
$PY make_cases.py || rc=1
echo "== run_cases"; $PY run_cases.py > out/run-cases.txt 2>&1; e=$?; cat out/run-cases.txt; echo "exit $e"; [ $e -eq 0 ] || rc=1
echo "== draft_gate"; $PY draft_gate.py > out/run-drafts.txt 2>&1; e=$?; cat out/run-drafts.txt; echo "exit $e"; [ $e -eq 0 ] || rc=1
echo "== prop_check"; $PY prop_check.py > out/prop-check.txt 2>&1; e=$?; cat out/prop-check.txt; echo "exit $e"; [ $e -eq 0 ] || rc=1
echo "== mutation_test"; $PY mutation_test.py > out/mutation-test.txt 2>&1; e=$?; cat out/mutation-test.txt; echo "exit $e"; [ $e -eq 0 ] || rc=1
echo "== end $(date '+%F %T %Z') rc=$rc"
exit $rc
