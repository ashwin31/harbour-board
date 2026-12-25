#!/usr/bin/env bash
# Do the main pages answer? Usage: ./check.sh [http://localhost:8000]
set -euo pipefail
base="${1:-http://localhost:8000}"

# The database needs some seconds to start, so ask for up to 30.
for _ in {1..30}; do
  code=$(curl -s -o /dev/null -w '%{http_code}' "$base/ready" || true)
  if [[ $code == 200 ]]; then break; fi
  sleep 1
done

for page in / /visits /health /ready; do
  code=$(curl -s -o /dev/null \
    -w '%{http_code}' "$base$page" || true)
  echo "$page $code"
  [[ $code == 200 ]] || exit 1
done
echo "Harbour Board answers."
