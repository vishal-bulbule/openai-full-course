"""Send ourselves a signed agent.session.idle event (the same format OpenAI signs with), then a forged one."""
import base64
import hashlib
import hmac
import json
import os
import time
import urllib.error
import urllib.request

secret = base64.b64decode(os.environ["OPENAI_WEBHOOK_SECRET"].removeprefix("whsec_"))
body = json.dumps({"id": "evt_test_1", "object": "event", "created_at": int(time.time()), "type": "agent.session.idle",
                   "data": {"id": open("last_session.txt").read().strip(), "environment_type": "openai_hosted"}}).encode()


def send(signing_key, label):
    msg_id, ts = "msg_test_1", str(int(time.time()))
    sig = base64.b64encode(hmac.new(signing_key, f"{msg_id}.{ts}.".encode() + body, hashlib.sha256).digest()).decode()
    req = urllib.request.Request("http://127.0.0.1:8012/webhook", body, method="POST", headers={
        "content-type": "application/json", "webhook-id": msg_id, "webhook-timestamp": ts, "webhook-signature": f"v1,{sig}"})
    try:
        print(f"[{label}] HTTP {urllib.request.urlopen(req).status}")
    except urllib.error.HTTPError as e:
        print(f"[{label}] HTTP {e.code}")


send(secret, "signed")
time.sleep(3)  # let the worker finish its check
send(b"not-the-secret", "forged")
time.sleep(1)
print("== DONE ==")
