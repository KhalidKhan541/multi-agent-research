# 🤖 AgentForge AI

A multi-agent research assistant where AI agents collaborate to answer complex questions.

## Agents

- **Researcher**: Searches the web for real-time information
- **Writer**: Synthesizes findings into comprehensive answers
- **Critic**: Reviews quality and requests revisions

## Tech Stack

- **Frontend**: Streamlit with custom CSS
- **Agent Framework**: LangGraph
- **LLM**: Cloudflare Workers AI (Llama 3 8B)
- **Search**: DuckDuckGo
- **Storage**: SQLite

## Setup

```bash
git clone https://github.com/KhalidKhan541/multi-agent-research.git
cd multi-agent-research
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

## License

MIT
