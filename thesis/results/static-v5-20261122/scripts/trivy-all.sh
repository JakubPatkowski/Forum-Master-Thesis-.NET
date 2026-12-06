#!/usr/bin/env bash
# Same flags as forum-dotnet/scripts/security-scan.sh pass 1 (JSON), run on extracted tag trees.
set -u
S=/tmp/claude-1000/-home-ubuntuwsl-projects-forum-dotnet/727a49a1-0bea-4f1e-9a21-d586765bad27/scratchpad/static5
T=~/.local/bin/trivy
CACHE=$S/trivy-cache
SKIP_DIRS="node_modules,frontend/node_modules,frontend/.next,backend/src/**/bin,backend/src/**/obj,backend/tests/**/bin,backend/tests/**/obj,frontend/src-tauri/target,.trivycache,k8s/ingress/tls"
echo "start $(date -Is)" > $S/trivy/timings.txt
for t in a-v3 a-v5 b-v3 b-v5; do
  st=$(date +%s)
  $T fs --cache-dir "$CACHE" --scanners vuln,secret,misconfig --severity HIGH,CRITICAL --ignore-unfixed \
    --skip-dirs "$SKIP_DIRS" --format json --output $S/trivy/trivy-$t.json $S/trees/$t > $S/trivy/trivy-$t.log 2>&1
  rc=$?
  echo "$t rc=$rc duration_s=$(( $(date +%s)-st )) end=$(date -Is)" >> $S/trivy/timings.txt
done
$T --cache-dir "$CACHE" --version > $S/trivy/trivy-version.txt 2>&1
echo "end $(date -Is)" >> $S/trivy/timings.txt
