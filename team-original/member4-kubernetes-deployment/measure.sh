#!/bin/bash
cd "$(dirname "$0")" || exit 1
K8S=k8s
URL="${URL:-http://$(minikube ip):30080}"
FRESH=0
LABEL="existing data volume"
if [ "$1" = "--fresh" ]; then FRESH=1; LABEL="empty data volume, database.sql imported"; fi

now() { perl -MTime::HiRes=time -e 'printf "%.3f", time'; }

stop_all() {
  kubectl delete deployment web mysql --ignore-not-found --wait=true > /dev/null 2>&1
  if [ "$FRESH" = 1 ]; then kubectl delete pvc mysql-pvc --ignore-not-found --wait=true > /dev/null 2>&1; fi
}

echo "URL: $URL"
echo "Startup time: 'kubectl apply' until /health = 200 ($LABEL)"
TOTAL=0
for i in 1 2 3; do
  stop_all
  START=$(now)
  kubectl apply -f "$K8S/" > /dev/null 2>&1 || { echo "kubectl apply failed"; exit 1; }
  until [ "$(curl -s -o /dev/null -w '%{http_code}' "$URL/health")" = "200" ]; do
    sleep 0.1
    awk -v s="$START" -v e="$(now)" 'BEGIN { exit !(e - s > 180) }' && { echo "Not ready after 180 s"; exit 1; }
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
