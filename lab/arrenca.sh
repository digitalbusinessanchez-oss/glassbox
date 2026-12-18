#!/usr/bin/env bash
# Aixeca el laboratori amb un sol comandament (R05):
#   bash lab/arrenca.sh vulnerable     o     bash lab/arrenca.sh endurida
# Projecte "demo-glassbox": l'emulador no toca cap recurs real de Firebase.
set -euo pipefail
CONFIG="${1:-vulnerable}"
DIR="$(cd "$(dirname "$0")" && pwd)"

firebase emulators:start --project demo-glassbox --config "$DIR/firebase.$CONFIG.json" &
PID=$!
trap 'kill $PID 2>/dev/null' EXIT INT TERM

echo "Esperant la base de dades de l'emulador..."
until curl -s -o /dev/null "http://127.0.0.1:9000/.json?ns=demo-glassbox-default-rtdb"; do sleep 1; done
python3 "$DIR/carrega_dades.py" "$CONFIG"
echo "Laboratori ($CONFIG) a punt: web http://127.0.0.1:5000 · UI http://127.0.0.1:4000"
wait $PID
