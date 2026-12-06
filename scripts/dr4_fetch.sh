#!/bin/sh
# Release-week wrapper around the frozen scripts src/gaia_xmatch.py and src/gaia_epochs.py.
# The Gaia archive rejects queries when overloaded (HTTP 503), and gaia_xmatch.py is not
# resumable, so this script waits for the archive, reruns the cross-match until no query
# failed, then reruns the epoch download until a clean pass adds no new file.
# It does not score anything. Usage: sh scripts/dr4_fetch.sh > results/logs/dr4_fetch.log 2>&1
cd "$(dirname "$0")/.." || exit 1
PY=.venv/bin/python
probe() {
  curl -s -m 60 -G "https://gea.esac.esa.int/tap-server/tap/sync" --data-urlencode "REQUEST=doQuery" \
    --data-urlencode "LANG=ADQL" --data-urlencode "FORMAT=csv" \
    --data-urlencode "QUERY=SELECT TOP 1 source_id FROM gaiadr4.gaia_source" | head -c 300
}
i=0
while [ $i -lt 400 ]; do            # up to about 66 hours
  i=$((i + 1))
  out=$(probe)
  case "$out" in
    source_id*) echo "$(date) archive accepts queries"; ;;
    *) echo "$(date) archive not ready: $(echo "$out" | tr -d '\n' | sed 's/<[^>]*>//g' | tail -c 160)"; sleep 600; continue ;;
  esac
  $PY src/gaia_xmatch.py --i-confirm-prereg-is-public
  if [ -f data/gaia_ids.csv ] && ! grep -q query_failed data/gaia_ids.csv; then
    echo "$(date) cross-match complete"; break
  fi
  echo "$(date) cross-match has failed queries; retrying in 10 min"; sleep 600
done
[ -f data/gaia_ids.csv ] && ! grep -q query_failed data/gaia_ids.csv || { echo "cross-match NOT complete; stopping"; exit 1; }
prev=-1; pass=0
while [ $pass -lt 60 ]; do
  pass=$((pass + 1))
  $PY src/gaia_epochs.py --i-confirm-prereg-is-public > results/logs/epochs_pass.log 2>&1
  cat results/logs/epochs_pass.log | tail -20
  n=$(ls data/gaia_epochs 2>/dev/null | wc -l | tr -d ' ')
  echo "$(date) epoch pass $pass: $n files"
  if ! grep -q "retry\|batch failed\|Traceback" results/logs/epochs_pass.log && [ "$n" = "$prev" ]; then
    echo "$(date) epoch download complete: $n files"; exit 0
  fi
  prev=$n; sleep 300
done
echo "epoch download NOT complete after $pass passes"; exit 1
