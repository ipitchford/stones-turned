#!/usr/bin/env bash
# Check the report against its record, then run its own analyses again.
#
#   PYTHON=python3 ./verify.sh            the record, then every analysis except the slow resampling for M1
#   PYTHON=python3 ./verify.sh --full     the same with the slow runs (about ten minutes more)
#   PYTHON=python3 ./verify.sh --record   the record only: no packages needed, a few seconds
#
# PYTHON must be Python 3.12 or later. The analyses need the packages in requirements.txt.
# Exit status: 0 everything passed, 1 a check failed, 2 the setup failed. Nothing in the package is changed.
set -u
cd "$(dirname "$0")" || exit 2
PY="${PYTHON:-python3}"; MODE="${1:-}"
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 LC_ALL=C.UTF-8
"$PY" -c 'import sys; sys.exit(sys.version_info < (3, 12))' || { echo "SETUP FAILED: Python 3.12 or later is needed"; exit 2; }
if grep -nE '^[[:space:]]*assert([[:space:](]|$)' verify/*.py; then echo "SETUP FAILED: a check depends on assert"; exit 2; fi

echo "== the report against its record"
"$PY" -I -O verify/check_report.py || { echo "FAILED: the record"; exit 1; }
[ "$MODE" = "--record" ] && { echo "PASSED: the record"; exit 0; }

"$PY" -c 'import numpy, pandas, scipy, statsmodels, openpyxl' 2>/dev/null || { echo "SETUP FAILED: pip install -r requirements.txt"; exit 2; }
echo "== the analyses, run again from the data"
if [ "$MODE" = "--full" ]; then PYTHON="$PY" bash verify/run_analyses.sh; else PYTHON="$PY" bash verify/run_analyses.sh --quick; fi || { echo "FAILED: the analyses"; exit 1; }
echo "PASSED: the record and the analyses"
