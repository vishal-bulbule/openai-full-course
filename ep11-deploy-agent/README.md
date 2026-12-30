# Ep 12: Deploy an AI agent to production with Docker

[Watch the video](https://www.youtube.com/watch?v=Hyw5Ql4VRzI&list=PLcYZxFosviVI)

The Claims Desk agent behind a streaming HTTP API (Server-Sent Events), in a
container that runs as a non-root user. It has liveness and readiness checks, a
cap on concurrent OpenAI calls, one retry layer with backoff, structured JSON
logs, and the same tool served as an MCP endpoint at `/mcp`. A mock upstream lets
you test load and failures with no key and no spend.

| File | What it does |
|---|---|
| `app/main.py` | FastAPI app: `/chat` (SSE), `/healthz`, `/readyz`, `/mcp` |
| `app/agent.py` | The agent and its read-only tool (fake data) |
| `app/limits.py` | `MAX_UPSTREAM` semaphore, timeouts, which errors to retry |
| `app/mcp_door.py` | `lookup_claim` as an MCP server, with allowed hosts |
| `app/mock_upstream.py` | A fake OpenAI for load and fault tests |
| `loadtest.py` | Opens N streams at once and reports time to first word |
| `Dockerfile` | `python:3.12-slim`, non-root user, graceful shutdown |

## Run it

```bash
docker build -t claims-desk .

# with the mock upstream: no key, $0
docker run --rm -p 8080:8080 -e MOCK_UPSTREAM=1 claims-desk

# with OpenAI
docker run --rm -p 8080:8080 -e OPENAI_API_KEY claims-desk
```

In a second terminal:

```bash
curl localhost:8080/healthz
curl localhost:8080/readyz
curl -N localhost:8080/chat -H 'content-type: application/json' -d '{"message": "Status of CLM-1042?"}'

# mock only: a busy upstream that clears on the third try, and a spend limit that must not be retried
curl -N localhost:8080/chat -H 'content-type: application/json' -H 'x-mock-fault: slow_down' -d '{"message": "hi"}'
curl -N localhost:8080/chat -H 'content-type: application/json' -H 'x-mock-fault: spend_limit' -d '{"message": "hi"}'

python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python loadtest.py 20
```

Without Docker: `pip install -r requirements.txt`, then
`MOCK_UPSTREAM=1 uvicorn app.main:app --port 8080`.

## Environment variables

| Variable | Needed | Default |
|---|---|---|
| `OPENAI_API_KEY` | yes, unless `MOCK_UPSTREAM=1` | |
| `OPENAI_MODEL` | no | `gpt-6-luna` |
| `MAX_UPSTREAM` | no | `10` OpenAI calls at once per container |
| `MOCK_UPSTREAM` | no | off; `1` uses the fake upstream |
| `MOCK_SECONDS` | no | `3` seconds per fake answer |
| `ALLOWED_HOSTS` | no | `localhost:*,127.0.0.1:*` (hosts the MCP endpoint answers on) |
| `PORT` | no | `8080` |

The image never contains the key: pass it at run time (`-e OPENAI_API_KEY`) or
from a secret store.

## Cost and cleanup

The mock costs nothing. A real chat turn is under $0.001. Stop the container
with Ctrl+C, and remove the image with `docker rmi claims-desk`.
