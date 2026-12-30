"""Short-lived Google access token from Application Default Credentials. No API key exists to leak."""
import google.auth
import google.auth.transport.requests

_creds, PROJECT = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])


def token():
    if not _creds.valid:  # tokens expire after about an hour: refresh, never export once
        _creds.refresh(google.auth.transport.requests.Request())
    return _creds.token
