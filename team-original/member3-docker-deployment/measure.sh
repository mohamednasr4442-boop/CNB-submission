#!/bin/bash
# Course Notice Board - Docker measurements (same method as Member 2).
#   ./measure.sh           3 restarts with the existing data volume, then 10 page requests
#   ./measure.sh --fresh   DELETES the project's data volume before each of the 3 starts
# Build first with: docker compose build
cd "$(dirname "$0")/.." || exit 1
URL="http://localhost:${WEB_PORT:-5001}"
DOWN=(docker compose down)
LABEL="existing data volume"
if [ "$1" = "--fresh" ]; then DOWN+=(-v); LABEL="empty data volume, database.sql imported"; fi

now() { perl -MTime::HiRes=time -e 'printf "%.3f", time'; }

echo "Startup time: 'docker compose up -d' until /health = 200 ($LABEL)"
TOTAL=0
for i in 1 2 3; do
  "${DOWN[@]}" > /dev/null 2>&1
  START=$(now)
  docker compose up -d > /dev/null 2>&1 || { echo "docker compose up failed"; exit 1; }
  until [ "$(curl -s -o /dev/null -w '%{http_code}' "$URL/health")" = "200" ]; do
    sleep 0.1
    awk -v s="$START" -v e="$(now)" 'BEGIN { exit !(e - s > 120) }' && { echo "Not ready after 120 s"; exit 1; }
  done
  T=$(awk -v s="$START" -v e="$(now)" 'BEGIN { printf "%.2f", e - s }')
  echo "  run $i: $T s"
  TOTAL=$(awk -v a="$TOTAL" -v b="$T" 'BEGIN { print a + b }')
done
awk -v t="$TOTAL" 'BEGIN { printf "  average: %.2f s\n", t / 3 }'

echo "Page response time: 10 x curl of $URL/"
for i in $(seq 1 10); do
  curl -s -o /dev/null -w '%{http_code} %{time_total}\n' "$URL/"
done | awk '{ printf "  request %d: HTTP %s  %.4f s\n", NR, $1, $2; s += $2 }
            END { printf "  average: %.4f s\n", s / NR }'
