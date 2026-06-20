import streamlit as st
from agents.graph import app
from memory.store import ConversationStore
from langchain_core.messages import HumanMessage
import time

st.set_page_config(page_title="AgentForge AI", page_icon="🤖", layout="wide")

# ---- CUSTOM CSS ----
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

.stApp { font-family: 'Inter', sans-serif; }

.hero {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    padding: 3rem;
    border-radius: 20px;
    color: white;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}

.hero::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -50%;
    width: 100%;
    height: 100%;
    background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
    animation: pulse 4s ease-in-out infinite;
}

@keyframes pulse {
    0%, 100% { transform: scale(1); opacity: 0.5; }
    50% { transform: scale(1.1); opacity: 0.8; }
}

.hero h1 { font-size: 2.8rem; font-weight: 700; margin: 0; position: relative; }
.hero p { font-size: 1.2rem; opacity: 0.85; margin: 1rem 0 0 0; position: relative; }

.agent-card {
    background: white;
    border-radius: 16px;
    padding: 1.5rem;
    box-shadow: 0 8px 30px rgba(0,0,0,0.08);
    border: 1px solid #f0f0f0;
    transition: all 0.3s;
    height: 100%;
}

.agent-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 15px 40px rgba(0,0,0,0.12);
    border-color: #667eea40;
}

.agent-icon {
    width: 60px;
    height: 60px;
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.8rem;
    margin-bottom: 1rem;
}

.agent-researcher { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }
.agent-writer { background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); }
.agent-critic { background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); }

.agent-card h3 { margin: 0 0 0.5rem 0; font-weight: 600; }
.agent-card p { margin: 0; color: #666; font-size: 0.9rem; }

.status-badge {
    display: inline-block;
    padding: 0.3rem 0.8rem;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    animation: glow 2s ease-in-out infinite;
}

.status-active { background: #43e97b20; color: #43e97b; }
.status-thinking { background: #4facfe20; color: #4facfe; }

@keyframes glow {
    0%, 100% { box-shadow: 0 0 5px currentColor; }
    50% { box-shadow: 0 0 20px currentColor; }
}

.chat-container {
    background: #f8f9fb;
    border-radius: 16px;
    padding: 1.5rem;
    margin: 1rem 0;
}

.msg-user {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 1rem 1.5rem;
    border-radius: 18px 18px 4px 18px;
    margin: 0.5rem 0;
    max-width: 80%;
    margin-left: auto;
    animation: slideIn 0.3s ease-out;
}

.msg-bot {
    background: white;
    color: #333;
    padding: 1rem 1.5rem;
    border-radius: 18px 18px 18px 4px;
    margin: 0.5rem 0;
    max-width: 85%;
    box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    animation: slideIn 0.3s ease-out;
}

@keyframes slideIn {
    from { opacity: 0; transform: translateY(15px); }
    to { opacity: 1; transform: translateY(0); }
}

.process-flow {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
    margin: 1.5rem 0;
    flex-wrap: wrap;
}

.flow-step {
    background: white;
    border-radius: 12px;
    padding: 0.8rem 1.2rem;
    text-align: center;
    box-shadow: 0 4px 15px rgba(0,0,0,0.05);
    min-width: 100px;
}

.flow-step.active {
    border: 2px solid #667eea;
    background: linear-gradient(135deg, #667eea10, #764ba210);
}

.flow-arrow { font-size: 1.5rem; color: #667eea; }

.stButton > button {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 0.7rem 2rem;
    font-weight: 600;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    transition: all 0.3s;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}
</style>
""", unsafe_allow_html=True)

# ---- HERO ----
st.markdown("""
<div class="hero">
    <h1>🤖 AgentForge AI</h1>
    <p>Watch multiple AI agents collaborate to research and answer your questions</p>
</div>
""", unsafe_allow_html=True)

# ---- AGENT CARDS ----
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("""
    <div class="agent-card">
        <div class="agent-icon agent-researcher">🔍</div>
        <h3>Researcher</h3>
        <p>Searches the web and gathers relevant information from multiple sources</p>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown("""
    <div class="agent-card">
        <div class="agent-icon agent-writer">✍️</div>
        <h3>Writer</h3>
        <p> synthesizes research into clear, comprehensive answers with structure</p>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown("""
    <div class="agent-card">
        <div class="agent-icon agent-critic">🔎</div>
        <h3>Critic</h3>
        <p>Reviews quality and accuracy, requesting revisions when needed</p>
    </div>
    """, unsafe_allow_html=True)

# ---- SIDEBAR ----
store = ConversationStore()

with st.sidebar:
    st.markdown("### 💬 History")
    conversations = store.get_conversations()
    for conv in conversations:
        col1, col2 = st.columns([4, 1])
        with col1:
            if st.button(f"📄 {conv['title'][:35]}", key=f"conv_{conv['id']}", use_container_width=True):
                st.session_state.messages = store.get_conversation(conv["id"])["messages"]
        with col2:
            if st.button("🗑️", key=f"del_{conv['id']}"):
                store.delete_conversation(conv["id"])
                st.rerun()

    if not conversations:
        st.info("No conversations yet")

# ---- CHAT ----
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    if message["role"] == "user":
        st.markdown(f'<div class="msg-user">{message["content"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="msg-bot">{message["content"]}</div>', unsafe_allow_html=True)

if prompt := st.chat_input("Ask a research question..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.markdown(f'<div class="msg-user">{prompt}</div>', unsafe_allow_html=True)

    with st.spinner("🤖 Agents collaborating..."):
        try:
            final_state = app.invoke({
                "messages": [HumanMessage(content=prompt)],
                "topic": prompt,
                "research_results": "",
                "draft_answer": "",
                "critique": "",
                "iteration": 0,
            })
            answer = final_state["draft_answer"]
            st.markdown(f'<div class="msg-bot">{answer}</div>', unsafe_allow_html=True)

            with st.expander("🔍 View Agent Process"):
                st.markdown(f"**Researcher found:** {final_state['research_results'][:500]}...")
                st.markdown(f"**Critic verdict:** {final_state['critique'][:300]}...")
                st.markdown(f"*Completed in {final_state['iteration']} iteration(s)*")

            st.session_state.messages.append({"role": "assistant", "content": answer})
            store.save_conversation(prompt[:50], st.session_state.messages)
        except Exception as e:
            st.error(f"Error: {str(e)}")
