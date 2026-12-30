# Bonus 1: Run the OpenAI agent on Google Cloud Run

The episode 12 container (`app/`, `Dockerfile`, unchanged) deployed to Cloud Run: image in Artifact Registry, the
OpenAI key in Secret Manager, a dedicated service account, and no public access.

## Run it

```bash
export PROJECT_ID=your-project REGION=us-central1
gcloud config set project $PROJECT_ID
gcloud services enable run.googleapis.com artifactregistry.googleapis.com cloudbuild.googleapis.com secretmanager.googleapis.com

gcloud artifacts repositories create claims-desk --repository-format=docker --location=$REGION
gcloud builds submit --tag $REGION-docker.pkg.dev/$PROJECT_ID/claims-desk/api:v1
printf '%s' "$OPENAI_API_KEY" | gcloud secrets create openai-key --replication-policy=automatic --data-file=-
gcloud iam service-accounts create claims-desk-run
gcloud secrets add-iam-policy-binding openai-key \
  --member=serviceAccount:claims-desk-run@$PROJECT_ID.iam.gserviceaccount.com --role=roles/secretmanager.secretAccessor
bash deploy.sh

URL=$(gcloud run services describe claims-desk --region $REGION --format='value(status.url)')
curl -N $URL/chat -H "Authorization: Bearer $(gcloud auth print-identity-token)" \
  -H 'content-type: application/json' -d '{"message": "Status of CLM-1042?"}'
```

`deploy.sh` sets `ALLOWED_HOSTS` to the service host so the `/mcp` endpoint answers on it (set `SERVICE_HOST` if your
URL differs). Environment variables are the same as episode 12.

## Cost and cleanup

Min instances 0, so it costs nothing when idle; a few requests stay inside the free tier. Delete everything:

```bash
gcloud run services delete claims-desk --region $REGION
gcloud artifacts repositories delete claims-desk --location $REGION
gcloud secrets delete openai-key
gcloud iam service-accounts delete claims-desk-run@$PROJECT_ID.iam.gserviceaccount.com
```
