<!-- Author: Vishal Bulbule -->
<!-- Date: 2026-12-31 -->

# OpenAI API Tutorial (Full Course)

## From your first API call to agents in production, one runnable folder per video

Hands-on OpenAI API tutorial in Python with the code from every episode: the Responses API, structured outputs,
function calling, RAG with file search, the Agents SDK, MCP servers, Docker deployment, evals and cost optimization.

[![OpenAI](https://img.shields.io/badge/OpenAI-Responses%20API%20%7C%20Agents%20SDK-412991?logo=openai&logoColor=white)](https://platform.openai.com/docs)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-Apache%202.0-0C56DC)](LICENSE)
[![Stars](https://img.shields.io/github/stars/vishal-bulbule/openai-full-course?style=flat&color=0C56DC)](https://github.com/vishal-bulbule/openai-full-course/stargazers)
[![YouTube](https://img.shields.io/badge/YouTube-OpenAI%20API%20Full%20Course-FF0000?logo=youtube&logoColor=white)](https://www.youtube.com/playlist?list=PLcYZxFosviVI)

> **About me**
>
> - **Vishal Bulbule**, founder of [TechTrapture](https://www.techtrapture.com)
> - Google Developer Expert for Google Cloud and AI, enterprise architect
> - Teaching Google Cloud and Agentic AI at [TechTrapture Academy](https://academy.techtrapture.com)
> - 5 years of Google Cloud content on [YouTube](https://youtube.com/@techtrapture)

This is the companion repository for the **OpenAI API Tutorial 2027 (Full Course)** playlist.
Most examples use the same fictional insurance company, the **Claims Desk**, so the ideas build on each other.

<details>
<summary><b>Topics covered</b></summary>

OpenAI API tutorial for beginners, OpenAI Python SDK, Responses API, conversation state, streaming, reasoning effort,
tokens and pricing, rate limits and retries, structured outputs with Pydantic, function calling, file search, vector
stores, RAG with citations, OpenAI Agents SDK, handoffs, guardrails, human-in-the-loop approval, Model Context Protocol
(MCP) servers, Docker deployment, Server-Sent Events, Agents API, webhooks, AI agent evaluation with promptfoo, prompt
caching, model routing, Batch API, circuit breakers and fallbacks, moderation, red teaming, Cloud Run, gpt-oss.

</details>

## What is covered

- **API basics**: the first call, a calorie tracker app, conversation memory, streaming and reasoning effort
- **Cost control**: count tokens, price a response, handle rate limits, then caching, routing and Batch
- **Reliable output**: JSON validated with Pydantic, plus business rules the schema can't express
- **Tools and data**: function calling against your own API, and RAG that refuses to answer without a citation
- **Agents**: handoffs, guardrails, human approval and your own MCP server
- **Production**: Docker, the hosted Agents API, evals with a release gate
- **Coming next**: fallbacks and red teaming, Cloud Run, gpt-oss on Google Cloud (code already here)

## Quick start

You need Python 3.12 and an OpenAI API key from [platform.openai.com](https://platform.openai.com/api-keys).

```bash
git clone https://github.com/vishal-bulbule/openai-full-course.git
cd openai-full-course/ep03-first-call

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

export OPENAI_API_KEY="sk-..."     # Windows PowerShell: $env:OPENAI_API_KEY="sk-..."
python first_call.py
```

- **Start anywhere.** Every folder has its own `requirements.txt` and a README with the commands from the video.
- **The key stays in the environment**, never in the code. `.gitignore` keeps `.env` files out of git.
- **Models:** most scripts default to the small `gpt-6-luna`. Where a folder's README lists `OPENAI_MODEL`, set it to try another model.
- **Cost:** each folder's README gives the cost of a run. Set a monthly budget on your OpenAI project first (Ep 6 shows how).
  Prices in the code are from the day of recording, so check the current pricing page.
- **Fake data only.** Every customer, claim, invoice and policy here is made up.

## Code by episode

Ep 1 and Ep 2 have no code: a concept episode and a tour of the OpenAI platform.
Folder numbers do not match episode numbers after Ep 3, so use this table.

| Episode | Folder | What it covers |
|---|---|---|
| 3 | [ep03-first-call](ep03-first-call/) | First Responses API call, token usage and cost per call |
| 4 | [ep03b-calorie-tracker](ep03b-calorie-tracker/) | Flask app: meal photo in, calories and macros out |
| 5 | [ep04-responses-api](ep04-responses-api/) | Three ways to keep memory, streaming, a reasoning-effort sweep |
| 6 | [ep05-pricing](ep05-pricing/) | Count tokens, price a response, read rate-limit headers, retry the right 429s |
| 7 | [ep06-structured-outputs](ep06-structured-outputs/) | Invoice PDFs to validated JSON with Pydantic |
| 8 | [ep07-function-calling](ep07-function-calling/) | The function-calling loop against a mock claims API, with idempotent writes |
| 9 | [ep08-file-search](ep08-file-search/) | Vector store of policy PDFs, metadata filters, citations |
| 10 | [ep09-agents-sdk](ep09-agents-sdk/) | Three agents with handoffs, guardrails and human approval |
| 11 | [ep10-mcp](ep10-mcp/) | Your own MCP server with token auth, and an agent that uses it |
| 12 | [ep11-deploy-agent](ep11-deploy-agent/) | The agent in a Docker container: streaming, health checks, retries, load test |
| 13 | [ep12-agents-api](ep12-agents-api/) | Nightly job on the hosted Agents API, a schedule, a webhook, and the self-hosted version |
| 14 | [ep13-evals](ep13-evals/) | promptfoo eval with code checks, an LLM judge and a release gate |
| 15 | [ep14-cost-latency](ep14-cost-latency/) | Prompt caching, model router, Fast mode, Batch and background mode |
| Next | [ep15-ship-production](ep15-ship-production/) | Circuit breaker, fallback chain, moderation, red-team suite, runbook |
| Next | [G1-cloud-run](G1-cloud-run/) | The Ep 12 container on Google Cloud Run |
| Next | [G2-gpt-oss](G2-gpt-oss/) | Managed gpt-oss on Google Cloud as the fallback model |

## Video walkthroughs

Every video below is in the
[OpenAI API Tutorial 2027 (Full Course) - Beginner to Production](https://www.youtube.com/playlist?list=PLcYZxFosviVI) playlist on YouTube.

### Get started (Ep 1 to 4)

Code: [ep03-first-call](ep03-first-call/), [ep03b-calorie-tracker](ep03b-calorie-tracker/)

<div align="center">
<table><tr><td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=ttPg6BYCmSE&list=PLcYZxFosviVI"><img src="https://i.ytimg.com/vi/ttPg6BYCmSE/mqdefault.jpg" width="250" alt="What Is OpenAI? (2027) | ChatGPT, GPT Models &amp; The AI Revolution"/><br/><b>What Is OpenAI? (2027) | ChatGPT, GPT Models &amp; The AI Revolution</b></a><br/><sub>Dec 04, 2026</sub></td><td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=hMZKaOOXkNU&list=PLcYZxFosviVI"><img src="https://i.ytimg.com/vi/hMZKaOOXkNU/mqdefault.jpg" width="250" alt="OpenAI Platform Tutorial (2027) | Playground, Projects, API Usage &amp; Logs"/><br/><b>OpenAI Platform Tutorial (2027) | Playground, Projects, API Usage &amp; Logs</b></a><br/><sub>Dec 05, 2026</sub></td><td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=MpWQAYLFXfM&list=PLcYZxFosviVI"><img src="https://i.ytimg.com/vi/MpWQAYLFXfM/mqdefault.jpg" width="250" alt="OpenAI API Tutorial for Beginners 2027 | API Key and First Python Call (Ep 3)"/><br/><b>OpenAI API Tutorial for Beginners 2027 | API Key and First Python Call (Ep 3)</b></a><br/><sub>Dec 07, 2026</sub></td></tr><tr><td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=3HmBHCKeA1k&list=PLcYZxFosviVI"><img src="https://i.ytimg.com/vi/3HmBHCKeA1k/mqdefault.jpg" width="250" alt="Build Your First AI App with the OpenAI API | AI Calorie Tracker"/><br/><b>Build Your First AI App with the OpenAI API | AI Calorie Tracker</b></a><br/><sub>Dec 07, 2026</sub></td></tr></table>
</div>

### Responses API, pricing and structured outputs (Ep 5 to 7)

Code: [ep04-responses-api](ep04-responses-api/), [ep05-pricing](ep05-pricing/), [ep06-structured-outputs](ep06-structured-outputs/)

<div align="center">
<table><tr><td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=XPtA4VUzqxk&list=PLcYZxFosviVI"><img src="https://i.ytimg.com/vi/XPtA4VUzqxk/mqdefault.jpg" width="250" alt="OpenAI Responses API Tutorial 2027 | Memory, Streaming, Reasoning"/><br/><b>OpenAI Responses API Tutorial 2027 | Memory, Streaming, Reasoning</b></a><br/><sub>Dec 08, 2026</sub></td><td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=3-cSuOTJYw0&list=PLcYZxFosviVI"><img src="https://i.ytimg.com/vi/3-cSuOTJYw0/mqdefault.jpg" width="250" alt="OpenAI API Pricing Tutorial 2027 | Tokens, Rate Limits, Spend Limits (Ep 6)"/><br/><b>OpenAI API Pricing Tutorial 2027 | Tokens, Rate Limits, Spend Limits (Ep 6)</b></a><br/><sub>Dec 21, 2026</sub></td><td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=MI-hD1e-mlI&list=PLcYZxFosviVI"><img src="https://i.ytimg.com/vi/MI-hD1e-mlI/mqdefault.jpg" width="250" alt="OpenAI Structured Outputs Tutorial | Generate Valid JSON with Pydantic &amp; Python (2027)"/><br/><b>OpenAI Structured Outputs Tutorial | Generate Valid JSON with Pydantic &amp; Python (2027)</b></a><br/><sub>Dec 29, 2026</sub></td></tr></table>
</div>

### Tools, RAG, agents and MCP (Ep 8 to 11)

Code: [ep07-function-calling](ep07-function-calling/), [ep08-file-search](ep08-file-search/), [ep09-agents-sdk](ep09-agents-sdk/), [ep10-mcp](ep10-mcp/)

<div align="center">
<table><tr><td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=38MNPj2o37c&list=PLcYZxFosviVI"><img src="https://i.ytimg.com/vi/38MNPj2o37c/mqdefault.jpg" width="250" alt="OpenAI Function Calling Tutorial | Connect GPT to Custom APIs with Python (2027)"/><br/><b>OpenAI Function Calling Tutorial | Connect GPT to Custom APIs with Python (2027)</b></a><br/><sub>Dec 22, 2026</sub></td><td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=pSIOXFDewRI&list=PLcYZxFosviVI"><img src="https://i.ytimg.com/vi/pSIOXFDewRI/mqdefault.jpg" width="250" alt="OpenAI File Search Tutorial | Build RAG Applications with Vector Stores, Semantic Search &amp; Citations"/><br/><b>OpenAI File Search Tutorial | Build RAG Applications with Vector Stores, Semantic Search &amp; Citations</b></a><br/><sub>Dec 28, 2026</sub></td><td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=WuCd0q8P4_0&list=PLcYZxFosviVI"><img src="https://i.ytimg.com/vi/WuCd0q8P4_0/mqdefault.jpg" width="250" alt="OpenAI Agents SDK Tutorial | Build AI Agents with Handoffs, Guardrails &amp; Human-in-the-Loop Approval"/><br/><b>OpenAI Agents SDK Tutorial | Build AI Agents with Handoffs, Guardrails &amp; Human-in-the-Loop Approval</b></a><br/><sub>Dec 28, 2026</sub></td></tr><tr><td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=XcghHVXMOnQ&list=PLcYZxFosviVI"><img src="https://i.ytimg.com/vi/XcghHVXMOnQ/mqdefault.jpg" width="250" alt="OpenAI MCP Server Tutorial | Build a Custom Model Context Protocol (MCP) Server"/><br/><b>OpenAI MCP Server Tutorial | Build a Custom Model Context Protocol (MCP) Server</b></a><br/><sub>Dec 23, 2026</sub></td></tr></table>
</div>

### Production: deploy, evaluate, cut cost (Ep 12 to 15)

Code: [ep11-deploy-agent](ep11-deploy-agent/), [ep12-agents-api](ep12-agents-api/), [ep13-evals](ep13-evals/), [ep14-cost-latency](ep14-cost-latency/)

<div align="center">
<table><tr><td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=Hyw5Ql4VRzI&list=PLcYZxFosviVI"><img src="https://i.ytimg.com/vi/Hyw5Ql4VRzI/mqdefault.jpg" width="250" alt="Deploy OpenAI AI Agents to Production with Docker | Complete Python Deployment Tutorial"/><br/><b>Deploy OpenAI AI Agents to Production with Docker | Complete Python Deployment Tutorial</b></a><br/><sub>Dec 26, 2026</sub></td><td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=EdPHl0IQRdU&list=PLcYZxFosviVI"><img src="https://i.ytimg.com/vi/EdPHl0IQRdU/mqdefault.jpg" width="250" alt="OpenAI Agents API Tutorial | Host &amp; Self-Host AI Agents with Python (Production Deployment)"/><br/><b>OpenAI Agents API Tutorial | Host &amp; Self-Host AI Agents with Python (Production Deployment)</b></a><br/><sub>Dec 24, 2026</sub></td><td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=XOrTRLvkgxw&list=PLcYZxFosviVI"><img src="https://i.ytimg.com/vi/XOrTRLvkgxw/mqdefault.jpg" width="250" alt="AI Agent Evaluation Tutorial | Test, Benchmark &amp; Red-Team AI Agents with Promptfoo"/><br/><b>AI Agent Evaluation Tutorial | Test, Benchmark &amp; Red-Team AI Agents with Promptfoo</b></a><br/><sub>Dec 25, 2026</sub></td></tr><tr><td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=kI7O-rtoKk8&list=PLcYZxFosviVI"><img src="https://i.ytimg.com/vi/kI7O-rtoKk8/mqdefault.jpg" width="250" alt="How to Reduce OpenAI API Costs by 94% | 7 Proven Cost Optimization Techniques for Developers"/><br/><b>How to Reduce OpenAI API Costs by 94% | 7 Proven Cost Optimization Techniques for Developers</b></a><br/><sub>Dec 27, 2026</sub></td></tr></table>
</div>

## Author

**Vishal Bulbule** - Google Developer Expert for Google Cloud and AI, founder of
[TechTrapture](https://www.techtrapture.com).

[YouTube](https://youtube.com/@techtrapture) |
[LinkedIn](https://www.linkedin.com/in/vishal-bulbule/) |
[Medium](https://vishalbulbule.medium.com/) |
[X](https://x.com/vishal__bulbule) |
[TechTrapture Academy](https://academy.techtrapture.com)

Issues and pull requests are welcome. If a script breaks on a newer SDK release,
open an issue with the folder name and the error.

## License

Apache License 2.0. See [LICENSE](LICENSE).

<img src="https://komarev.com/ghpvc/?username=vishal-bulbule-openai-full-course&label=Repo%20Views&color=1E3A8A&style=for-the-badge" alt="repo views"/>
