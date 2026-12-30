#!/usr/bin/env bash
# The console deploy from this video, as one gcloud command (optional; same settings, same result).
# Set PROJECT_ID first. SERVICE_HOST is the service URL host, without https:// (known after the first deploy).
set -euo pipefail
: "${PROJECT_ID:?set PROJECT_ID}"
REGION="${REGION:-us-central1}"
PROJECT_NUMBER="$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')"
SERVICE_HOST="${SERVICE_HOST:-claims-desk-${PROJECT_NUMBER}.${REGION}.run.app}"

gcloud run deploy claims-desk \
  --project "$PROJECT_ID" \
  --image "${REGION}-docker.pkg.dev/${PROJECT_ID}/claims-desk/api:v1" \
  --region "$REGION" \
  --no-allow-unauthenticated \
  --service-account "claims-desk-run@${PROJECT_ID}.iam.gserviceaccount.com" \
  --update-secrets OPENAI_API_KEY=openai-key:1 \
  --set-env-vars "MAX_UPSTREAM=10,ALLOWED_HOSTS=${SERVICE_HOST}" \
  --timeout 900 --concurrency 20 --max-instances 5 --min-instances 0 \
  --cpu 1 --memory 512Mi
