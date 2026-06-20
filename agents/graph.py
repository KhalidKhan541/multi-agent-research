from typing import TypedDict, Annotated, Sequence, Any, Mapping, Optional, List
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain.llms.base import LLM
from tools.web_search import web_search
from config import CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN, LLM_MODEL
import httpx


class CloudflareLLM(LLM):
    account_id: str = ""
    api_token: str = ""
    model: str = ""

    @property
    def _llm_type(self) -> str:
        return "cloudflare_workers_ai"

    def _call(self, prompt: str, stop: Optional[List[str]] = None, **kwargs: Any) -> str:
        url = f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run/{self.model}"
        headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json",
        }
        payload = {"messages": [{"role": "user", "content": prompt}]}
        response = httpx.post(url, json=payload, headers=headers, timeout=60.0)
        data = response.json()
        if data.get("success"):
            return data["result"]["response"]
        raise Exception(f"Cloudflare API error: {data.get('errors')}")

    @property
    def _identifying_params(self) -> Mapping[str, Any]:
        return {"account_id": self.account_id, "model": self.model}


class AgentState(TypedDict):
    messages: Annotated[Sequence[HumanMessage | AIMessage | SystemMessage], "The messages in the conversation"]
    research_results: str
    draft_answer: str
    critique: str
    iteration: int
    topic: str


def get_llm():
    return CloudflareLLM(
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
    return {**state, "research_results": response, "iteration": state.get("iteration", 0) + 1}


def writer_agent(state: AgentState) -> AgentState:
    llm = get_llm()
    messages = [
        SystemMessage(content="You are an expert writer. Write a comprehensive, well-structured answer based on the research results. Be factual, use clear headings and bullet points."),
        HumanMessage(content=f"Topic: {state['topic']}\n\nResearch Results:\n{state['research_results']}"),
    ]
    response = llm.invoke(messages)
    return {**state, "draft_answer": response}


def critic_agent(state: AgentState) -> AgentState:
    llm = get_llm()
    messages = [
        SystemMessage(content="You are a quality reviewer. Evaluate the draft answer. If it's good, say APPROVE. If it needs work, say REVISE with specific feedback."),
        HumanMessage(content=f"Topic: {state['topic']}\n\nDraft Answer:\n{state['draft_answer']}\n\nResearch Results:\n{state['research_results']}"),
    ]
    response = llm.invoke(messages)
    return {**state, "critique": response}


def should_continue(state: AgentState) -> str:
    iteration = state.get("iteration", 0)
    critique = state.get("critique", "")
    if iteration >= 3 or "APPROVE" in critique.upper():
        return "finalize"
    return "revise"


workflow = StateGraph(AgentState)
workflow.add_node("researcher", researcher_agent)
workflow.add_node("writer", writer_agent)
workflow.add_node("critic", critic_agent)
workflow.add_node("finalize", lambda state: state)
workflow.set_entry_point("researcher")
workflow.add_edge("researcher", "writer")
workflow.add_edge("writer", "critic")
workflow.add_conditional_edges("critic", should_continue, {"revise": "writer", "finalize": "finalize"})
workflow.add_edge("finalize", END)
app = workflow.compile()
