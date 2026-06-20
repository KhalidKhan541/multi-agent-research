import streamlit as st
from agents.graph import app
from memory.store import ConversationStore
from langchain_core.messages import HumanMessage, AIMessage

st.set_page_config(
    page_title="ResearchAI - Multi-Agent Research Assistant",
    page_icon="🔬",
    layout="wide",
)

st.title("🔬 ResearchAI - Multi-Agent Research Assistant")
st.markdown("AI agents collaborate to research and answer your complex questions.")

store = ConversationStore()

with st.sidebar:
    st.header("💬 Conversations")

    conversations = store.get_conversations()
    for conv in conversations:
        col1, col2 = st.columns([3, 1])
        with col1:
            if st.button(f"📄 {conv['title'][:30]}", key=f"conv_{conv['id']}"):
                st.session_state.messages = store.get_conversation(conv["id"])["messages"]
                st.session_state.loaded = True
        with col2:
            if st.button("🗑️", key=f"del_{conv['id']}"):
                store.delete_conversation(conv["id"])
                st.rerun()

    st.markdown("---")
    st.markdown("### How it works")
    st.markdown("""
    1. **Researcher** searches the web
    2. **Writer** drafts an answer
    3. **Critic** reviews quality
    4. Iterates until approved
    """)

if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.loaded = False

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask a research question..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        status = st.status("🤖 Agents working...", expanded=True)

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
            status.update(label="✅ Research complete!", state="complete", expanded=False)
            st.markdown(answer)

            with st.expander("🔍 View Research Process"):
                st.markdown("**Research Findings:**")
                st.markdown(final_state["research_results"])
                st.markdown("**Quality Review:**")
                st.markdown(final_state["critique"])
                st.markdown(f"*Completed in {final_state['iteration']} iteration(s)*")

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
            })

        except Exception as e:
            status.update(label=f"❌ Error: {str(e)}", state="error")
            st.error(f"An error occurred: {str(e)}")

    if st.session_state.messages:
        title = prompt[:50]
        store.save_conversation(title, st.session_state.messages)
