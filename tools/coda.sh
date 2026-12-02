#!/bin/bash
# Uso: coda.sh <cartella> - legge <cartella>/videos.txt e shorts.txt (id|titolo|...)
set -u
D="$1"; H="$(cd "$(dirname "$0")" && pwd)"; PY="${PYTHON:-python3}"
mkdir -p "$D/trascrizioni" "$D/fotogrammi"
run() { # file passo inizio
  [ -f "$D/$1" ] || return 0
  cut -d'|' -f1 "$D/$1" | while read -r v; do
    [ -s "$D/trascrizioni/$v.json" ] || "$PY" "$H/tr.py" "$v" "$D/trascrizioni/$v.json" </dev/null
    [ -d "$D/fotogrammi/$v" ] || "$PY" "$H/frames.py" "$v" "$D/fotogrammi/$v" "$2" "$3" </dev/null
  done
}
run videos.txt 30 10
run shorts.txt 5 1
