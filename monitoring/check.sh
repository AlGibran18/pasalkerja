#!/usr/bin/env bash
# Check that the three services run and are connected to each other.
set -euo pipefail

fetch() { curl --fail --silent --show-error --max-time 10 "$@"; }

fetch localhost:8000/health | grep --quiet '"status":"ok"'
# A wrong request is refused before it can cost a request to the model.
code=$(curl --silent --output /dev/null --write-out '%{http_code}' --json '{"question": " "}' localhost:8000/ask)
[ "$code" = 422 ]

for _ in $(seq 20); do
  up=$(fetch 'localhost:9090/api/v1/query?query=up%7Bjob%3D%22pasalkerja%22%7D')
  if grep --quiet '"1"\]' <<<"$up"; then break; fi
  sleep 2
done
grep --quiet '"1"\]' <<<"$up"

fetch localhost:3000/api/dashboards/uid/pasalkerja | grep --quiet '"title":"PasalKerja"'
# This also fails when Prometheus does not know "anchored", which the dashboard needs.
fetch --json '{"queries":[{"refId":"A","datasource":{"uid":"prometheus"},"expr":"increase(pasalkerja_answers_total[5m] anchored)","instant":true}],"from":"now-5m","to":"now"}' \
  localhost:3000/api/ds/query | grep --quiet '"outcome":"refused"'
echo "The API, Prometheus, and Grafana work together."
