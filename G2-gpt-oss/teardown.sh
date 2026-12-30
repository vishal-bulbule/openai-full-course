#!/usr/bin/env bash
# What this episode created in your project. Prints the delete commands only; review them, then run them yourself.
# Order matters: delete the alert policy FIRST. A log metric that an alert policy still uses cannot be deleted.
: "${PROJECT_ID:?set PROJECT_ID}"
echo "gcloud monitoring policies list --project $PROJECT_ID --filter='displayName=\"Claims Desk on fallback\"' --format='value(name)'  # then: gcloud monitoring policies delete <name>"
echo "gcloud logging metrics delete claims_desk_fallback --project $PROJECT_ID"
echo "gcloud iam service-accounts delete claims-desk-fallback@$PROJECT_ID.iam.gserviceaccount.com --project $PROJECT_ID"
echo "Managed gpt-oss: nothing to delete. No endpoint, no GPU, \$0 when idle."
