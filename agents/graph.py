from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, END
from langchain_cloudflare.llms import CloudflareWorkersAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from tools.web_search import web_search
from config import CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN, LLM_MODEL


class AgentState(TypedDict):
    messages: Annotated[Sequence[HumanMessage | AIMessage | SystemMessage], "The messages in the conversation"]
    research_results: str
    draft_answer: str
    critique: str
    iteration: int
    topic: str


def get_llm():
    return CloudflareWorkersAI(
        account_id=CLOUDFLARE_ACCOUNT_ID,
        api_token=CLOUDFLARE_API_TOKEN,
        model=LLM_MODEL,
    )


def researcher_agent(state: AgentState) -> AgentState:
    llm = get_llm()
    topic = state["topic"]

    search_results = web_search(topic, max_results=5)

    messages = [
        SystemMessage(content="You are a research assistant. Summarize the following search results into key findings relevant to the user's question."),
        HumanMessage(content=f"Topic: {topic}\n\nSearch Results:\n{search_results}"),
    ]

    response = llm.invoke(messages)

    return {
        **state,
        "research_results": response,
        "iteration": state.get("iteration", 0) + 1,
    }


def writer_agent(state: AgentState) -> AgentState:
    llm = get_llm()

    messages = [
        SystemMessage(content="""You are an expert writer. Write a comprehensive, well-structured answer based on the research results.
- Be factual and cite sources when possible
- Use clear headings and bullet points
- Keep it concise but thorough
- If the research is insufficient, say so"""),
        HumanMessage(content=f"Topic: {state['topic']}\n\nResearch Results:\n{state['research_results']}"),
    ]

    response = llm.invoke(messages)

    return {
        **state,
        "draft_answer": response,
    }


def critic_agent(state: AgentState) -> AgentState:
    llm = get_llm()

    messages = [
        SystemMessage(content="""You are a quality reviewer. Evaluate the draft answer and provide:
1. Is the answer accurate and complete? (YES/NO)
2. What's missing or could be improved?
3. Your verdict: APPROVE or REVISE with specific feedback"""),
        HumanMessage(content=f"Topic: {state['topic']}\n\nDraft Answer:\n{state['draft_answer']}\n\nResearch Results:\n{state['research_results']}"),
    ]

    response = llm.invoke(messages)

    return {
        **state,
        "critique": response,
    }


def should_continue(state: AgentState) -> str:
    iteration = state.get("iteration", 0)
    critique = state.get("critique", "")

    if iteration >= 3:
        return "finalize"

    if "APPROVE" in critique.upper():
        return "finalize"

    return "revise"


def finalize_answer(state: AgentState) -> AgentState:
    return state


workflow = StateGraph(AgentState)

workflow.add_node("researcher", researcher_agent)
workflow.add_node("writer", writer_agent)
workflow.add_node("critic", critic_agent)
workflow.add_node("finalize", finalize_answer)

workflow.set_entry_point("researcher")
workflow.add_edge("researcher", "writer")
workflow.add_edge("writer", "critic")
workflow.add_conditional_edges(
    "critic",
    should_continue,
    {
        "revise": "writer",
        "finalize": "finalize",
    },
)
workflow.add_edge("finalize", END)

app = workflow.compile()
