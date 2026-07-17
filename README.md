<div align="center">

# AgentForge AI

### Multi-Agent Research Assistant Where AI Agents Collaborate

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![LangGraph](https://img.shields.io/badge/framework-LangGraph-orange.svg)](https://github.com/langchain-ai/langgraph)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-red.svg)](https://streamlit.io)

---

*Watch three AI agents collaborate in real-time to research, write, and critique answers to your complex questions.*

[**Live Demo**](#quick-start) · [**How It Works**](#architecture) · [**Deploy with Docker**](#docker-deployment)

</div>

---

## What Is This?

AgentForge AI is a multi-agent system where specialized AI agents work together in a loop:

```
You ask a question
    ↓
🔍 Researcher → searches the web, gathers facts
    ↓
✍️ Writer → synthesizes findings into a structured answer
    ↓
🔎 Critic → reviews quality, requests revisions if needed
    ↓
    ↻ (loops back to Writer if not approved, max 3 iterations)
    ↓
📄 Final answer delivered
```

Unlike a single LLM call, this system **self-corrects** — the Critic agent can send work back to the Writer until the answer meets quality standards.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit Frontend                        │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌───────────────┐  │
│  │  Chat   │  │ History │  │  Agent  │  │    Process     │  │
│  │  Input  │  │ Sidebar │  │  Cards  │  │    Viewer      │  │
│  └────┬────┘  └────┬────┘  └─────────┘  └───────────────┘  │
│       │            │                                        │
│  ┌────▼────────────▼────────────────────────────────────┐   │
│  │              LangGraph State Machine                  │   │
│  │                                                       │   │
│  │   ┌───────────┐    ┌──────────┐    ┌──────────┐     │   │
│  │   │ Researcher│───▶│  Writer  │───▶│  Critic  │     │   │
│  │   └───────────┘    └──────────┘    └────┬─────┘     │   │
│  │        ▲                                │            │   │
│  │        │         ┌──────────┐           │            │   │
│  │        └─────────│ Revise   │◀──────────┘            │   │
│  │                  └──────────┘    (if REVISE)         │   │
│  │                                                       │   │
│  │              ┌──────────┐                             │   │
│  │              │ Finalize │ (if APPROVE or max iters)   │   │
│  │              └──────────┘                             │   │
│  └───────────────────────────────────────────────────────┘   │
│                          │                                   │
│  ┌───────────────────────▼───────────────────────────────┐   │
│  │                    External Services                   │   │
│  │  ┌──────────────┐  ┌────────────┐  ┌──────────────┐  │   │
│  │  │  Cloudflare  │  │ DuckDuckGo │  │   SQLite     │  │   │
│  │  │  Workers AI  │  │   Search   │  │   Storage    │  │   │
│  │  └──────────────┘  └────────────┘  └──────────────┘  │   │
│  └───────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## Agent Roles

| Agent | Role | What It Does |
|-------|------|--------------|
| **Researcher** 🔍 | Information Gathering | Searches the web via DuckDuckGo, extracts key findings from multiple sources |
| **Writer** ✍️ | Content Synthesis | Transforms raw research into structured, comprehensive answers with headings and bullet points |
| **Critic** 🔎 | Quality Assurance | Evaluates accuracy, completeness, and clarity — sends back for revision or approves |

### The Loop

1. **Researcher** runs first — always
2. **Writer** drafts an answer from the research
3. **Critic** evaluates the draft
   - If `APPROVE` → answer is delivered
   - If `REVISE` → Writer gets feedback and rewrites
4. Maximum **3 iterations** to prevent infinite loops

---

## Tech Stack

| Layer | Technology | Why |
|-------|------------|-----|
| **Frontend** | Streamlit | Rapid prototyping, built-in chat UI, custom CSS support |
| **Agent Framework** | LangGraph | State machines for agent orchestration, conditional routing |
| **LLM** | Cloudflare Workers AI (Llama 3 8B) | Free tier, fast inference, no API key needed for basic usage |
| **Web Search** | DuckDuckGo | Privacy-first, no API key required |
| **Storage** | SQLite | Zero-config persistent conversation history |
| **Deployment** | Docker | One-command deployment anywhere |

---

## Quick Start

### Prerequisites

- Python 3.11+
- A [Cloudflare account](https://dash.cloudflare.com/sign-up) (free tier works)
- Cloudflare API token with Workers AI permissions

### Installation

```bash
# Clone the repo
git clone https://github.com/KhalidKhan541/multi-agent-research.git
cd multi-agent-research

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your Cloudflare credentials

# Run the app
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `CLOUDFLARE_ACCOUNT_ID` | Yes | Your Cloudflare account ID |
| `CLOUDFLARE_API_TOKEN` | Yes | API token with Workers AI permissions |

### Getting Cloudflare Credentials

1. Go to [Cloudflare Dashboard](https://dash.cloudflare.com)
2. Click your avatar → **My Profile** → **API Tokens**
3. Click **Create Token**
4. Use the **Workers AI** template or create a custom token with:
   - `Account > Workers AI > Read` permission
5. Copy the token and your Account ID (visible on the dashboard)

### LLM Model

Default: `@cf/meta/llama-3-8b-instruct`

To change the model, edit `config.py`:

```python
LLM_MODEL = "@cf/meta/llama-3-8b-instruct"  # Default
# Other options:
# LLM_MODEL = "@cf/meta/llama-3-70b-instruct"  # Larger, better quality
# LLM_MODEL = "@cf/mistral/mistral-7b-instruct"  # Alternative
```

---

## Docker Deployment

### Build and Run

```bash
docker build -t agentforge-ai .
docker run -p 8501:8501 --env-file .env agentforge-ai
```

### Docker Compose

```yaml
version: '3.8'
services:
  agentforge:
    build: .
    ports:
      - "8501:8501"
    env_file:
      - .env
    restart: unless-stopped
```

```bash
docker-compose up -d
```

---

## Project Structure

```
multi-agent-research/
├── app.py                  # Streamlit UI with custom CSS
├── config.py               # Environment variables and model config
├── requirements.txt        # Python dependencies
├── Dockerfile              # Container deployment
├── .env.example            # Environment template
│
├── agents/
│   ├── __init__.py
│   └── graph.py            # LangGraph workflow, agent definitions, Cloudflare LLM
│
├── memory/
│   ├── __init__.py
│   └── store.py            # SQLite conversation storage
│
└── tools/
    ├── __init__.py
    └── web_search.py       # DuckDuckGo search wrapper
```

---

## How It Works (Deep Dive)

### 1. State Management

The system uses a `TypedDict` to track the conversation state:

```python
class AgentState(TypedDict):
    messages: Sequence[Message]    # Full conversation history
    research_results: str          # Raw findings from Researcher
    draft_answer: str              # Current draft from Writer
    critique: str                  # Feedback from Critic
    iteration: int                 # Current loop count (max 3)
    topic: str                     # Original user question
```

### 2. Custom LLM Wrapper

A `CloudflareLLM` class extends LangChain's base `LLM` to call Cloudflare Workers AI:

```python
class CloudflareLLM(LLM):
    def _call(self, prompt: str, **kwargs) -> str:
        url = f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run/{self.model}"
        response = httpx.post(url, json=payload, headers=headers, timeout=60.0)
        return data["result"]["response"]
```

### 3. Conditional Routing

The Critic agent controls the flow:

```python
def should_continue(state: AgentState) -> str:
    if iteration >= 3 or "APPROVE" in critique.upper():
        return "finalize"
    return "revise"
```

---

## Features

- **Real-time Agent Collaboration** — Watch agents work together in the UI
- **Self-Correcting Answers** — Critic sends back drafts for improvement
- **Conversation History** — All chats saved to SQLite, browsable in sidebar
- **Custom UI** — Polished interface with animated agent cards and process flow
- **Docker Ready** — One-command deployment
- **Free Tier Friendly** — Uses Cloudflare Workers AI free tier + DuckDuckGo

---

## API Reference

### Cloudflare Workers AI

```python
POST https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{model}
Headers:
  Authorization: Bearer {api_token}
  Content-Type: application/json
Body:
  {"messages": [{"role": "user", "content": "..."}]}
```

### DuckDuckGo Search

```python
from duckduckgo_search import DDGS

with DDGS() as ddgs:
    results = list(ddgs.text("query", max_results=5))
```

---

## Limitations

- **LLM Quality** — Llama 3 8B is good but not GPT-4 level; larger models available on Cloudflare
- **Search Rate Limits** — DuckDuckGo may throttle rapid requests
- **Single User** — SQLite doesn't support concurrent users; swap to PostgreSQL for production
- **No Streaming** — Responses appear after full generation; streaming support planned

---

## Roadmap

- [ ] Streaming responses for real-time output
- [ ] Multi-language support
- [ ] Export conversations as Markdown/PDF
- [ ] Custom agent creation UI
- [ ] PostgreSQL backend for multi-user support
- [ ] WebSocket-based live agent status updates
- [ ] Support for multiple LLM providers (OpenAI, Anthropic, local models)

---

## Contributing

1. Fork the repo
2. Create a feature branch (`git checkout -b feat/add-agent`)
3. Commit your changes (`git commit -m 'feat: add new agent type'`)
4. Push to the branch (`git push origin feat/add-agent`)
5. Open a Pull Request

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">

**Built with LangGraph · Powered by Cloudflare Workers AI**

</div>
