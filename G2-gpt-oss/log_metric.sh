#!/usr/bin/env bash
# The console builds the same metric in the video (Logs Explorer -> Create metric). This is the gcloud version, for CI.
set -euo pipefail
: "${PROJECT_ID:?set PROJECT_ID}"
gcloud logging metrics create claims_desk_fallback \
  --project "$PROJECT_ID" \
  --description "Claims Desk answers that did NOT come from the primary OpenAI model" \
  --log-filter "logName=\"projects/${PROJECT_ID}/logs/claims-desk\" AND jsonPayload.fallback_used=true"
