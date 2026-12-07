#!/bin/sh
# Release-week wrapper around the frozen scripts src/gaia_xmatch.py and src/gaia_epochs.py
# (amendment 1, section B; notes/decisions.md 7 Dec 2026). The Gaia archive rejects queries
# when overloaded (HTTP 503). The cross-match runs through scripts/dr4_xmatch.py (same query
# as the frozen src/gaia_xmatch.py, resumable, exact integer ids). Then the epoch download (batches of 50, the
# anonymous DataLink limit) is rerun until a clean pass adds no new file. It scores nothing.
# Usage: sh scripts/dr4_fetch.sh >> results/logs/dr4_fetch.log 2>&1
cd "$(dirname "$0")/.." || exit 1
PY=.venv/bin/python
$PY scripts/dr4_xmatch.py --i-confirm-prereg-is-public || { echo "cross-match NOT complete; stopping"; exit 1; }
echo "$(date) cross-match complete"
prev=-1; pass=0
while [ $pass -lt 200 ]; do
  pass=$((pass + 1))
  $PY src/gaia_epochs.py --i-confirm-prereg-is-public --batch 50 2>&1 | grep -v "^<\|^$\|^INFO\|^request\|^problems\|^The server" > results/logs/epochs_pass.log
  tail -8 results/logs/epochs_pass.log | cut -c1-200
  n=$(ls data/gaia_epochs 2>/dev/null | wc -l | tr -d ' ')
  echo "$(date) epoch pass $pass: $n files"
  if ! grep -q "retry\|batch failed\|Traceback" results/logs/epochs_pass.log && [ "$n" = "$prev" ]; then
    echo "$(date) epoch download complete: $n files"; exit 0
  fi
  prev=$n; sleep 300
done
echo "epoch download NOT complete after $pass passes"; exit 1
