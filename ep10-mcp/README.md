# Ep 11: Build and secure your own MCP server

[Watch the video](https://www.youtube.com/watch?v=XcghHVXMOnQ&list=PLcYZxFosviVI)

A fake claims API served as an MCP server (official MCP Python SDK) behind a
bearer token, and an Agents SDK agent that uses it. The agent only sees the
tools you allow, and `create_claim` always asks for approval. One claim note
contains a prompt injection, to show that tool output is data, not instructions.

| File | What it does |
|---|---|
| `claims_server.py` | MCP server on `http://127.0.0.1:8010/mcp` with three tools and token auth |
| `agent.py` | The agent: Streamable HTTP client, tool filter, approval on `create_claim` |

## Run it

Two terminals, both with the venv active and the same token:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."
export CLAIMS_DESK_TOKEN="$(openssl rand -hex 16)"   # use the same value in both terminals

# terminal 1
python claims_server.py

# terminal 2
python agent.py "What is the status of claim CLM-1042?"
python agent.py "Open a claim on policy POL-2290: cracked windscreen, 400 dollars"
curl -i http://127.0.0.1:8010/mcp                     # no token: 401
```

## Environment variables

| Variable | Needed | Default |
|---|---|---|
| `OPENAI_API_KEY` | yes (agent) | |
| `CLAIMS_DESK_TOKEN` | yes (server and agent) | |
| `OPENAI_MODEL` | no | `gpt-6-luna` |

## Cost and cleanup

Under $0.001 per question. Stop the server with Ctrl+C; its claims live in memory.
