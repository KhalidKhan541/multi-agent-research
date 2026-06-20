# 🔬 ResearchAI - Multi-Agent Research Assistant

A multi-agent system where AI agents collaborate to research and answer complex questions. Built with LangGraph for agent orchestration.

## Features

- **Multi-Agent Collaboration**: Researcher, Writer, and Critic agents work together
- **Web Search**: Agents search the web for real-time information
- **Quality Control**: Critic agent reviews answers before delivery
- **Iterative Improvement**: System revises until quality standards are met
- **Conversation History**: Save and load past conversations (SQLite)

## Agents

| Agent | Role |
|-------|------|
| 🔍 Researcher | Searches the web and summarizes findings |
| ✍️ Writer | Drafts comprehensive answers |
| 🔎 Critic | Reviews quality and requests revisions |

## Tech Stack

- **Frontend**: Streamlit
- **Agent Framework**: LangGraph
- **LLM**: Cloudflare Workers AI (Llama 3 8B) - Free tier
- **Search**: DuckDuckGo API
- **Storage**: SQLite

## Setup

### 1. Get Cloudflare Workers AI (Free)

1. Sign up at [cloudflare.com](https://dash.cloudflare.com/sign-up)
2. Go to Workers & Pages → AI
3. Get your Account ID and API Token

### 2. Install

```bash
git clone https://github.com/yourusername/multi-agent-research.git
cd multi-agent-research
pip install -r requirements.txt
```

### 3. Configure

```bash
cp .env.example .env
# Edit .env with your Cloudflare credentials
```

### 4. Run

```bash
streamlit run app.py
```

### 5. Docker (Optional)

```bash
docker build -t researchai .
docker run -p 8501:8501 --env-file .env researchai
```

## Project Structure

```
multi-agent-research/
├── app.py              # Streamlit frontend
├── config.py           # Configuration
├── agents/
│   ├── __init__.py
│   └── graph.py        # LangGraph agent workflow
├── tools/
│   ├── __init__.py
│   └── web_search.py   # DuckDuckGo search
├── memory/
│   ├── __init__.py
│   └── store.py        # SQLite conversation store
├── requirements.txt
├── Dockerfile
└── README.md
```

## How It Works

1. User asks a question
2. **Researcher** searches the web and summarizes findings
3. **Writer** drafts a comprehensive answer
4. **Critic** reviews for accuracy and completeness
5. If approved → answer is returned
6. If revisions needed → Writer tries again (max 3 iterations)

## License

MIT
