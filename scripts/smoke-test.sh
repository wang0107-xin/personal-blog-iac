#!/usr/bin/env bash
set -euo pipefail

namespace="${NAMESPACE:-blog}"
timeout_seconds="${SMOKE_TIMEOUT_SECONDS:-180}"
deadline=$((SECONDS + timeout_seconds))

until kubectl -n "${namespace}" rollout status deployment/backend --timeout=20s; do
  if ((SECONDS >= deadline)); then
    echo "Backend rollout did not become ready" >&2
    exit 1
  fi
  sleep 5
done

until kubectl -n "${namespace}" rollout status deployment/frontend --timeout=20s; do
  if ((SECONDS >= deadline)); then
    echo "Frontend rollout did not become ready" >&2
    exit 1
  fi
  sleep 5
done

kubectl -n "${namespace}" run blog-smoke-local \
  --rm -i --restart=Never \
  --image=curlimages/curl:8.10.1 \
  --command -- sh -ec '
    curl -fsS http://frontend:8080/ >/dev/null
    curl -fsS http://frontend:8080/api/articles/categories >/dev/null
    echo "Blog smoke test passed"
  '
