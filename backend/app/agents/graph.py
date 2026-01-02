from typing import TypedDict, List
from app.agents.router import classify_query
from app.core.rag_pipeline import run_rag
from app.core.llm import get_llm
from langgraph.graph import StateGraph

class AgentState(TypedDict):
    query: str
    category: str
    retrieved_chunks: List[dict]
    answer: str

def route_query(state: AgentState) -> AgentState:
    category = classify_query(state["query"])
    state["category"] = category
    return state

def run_general_llm(state: AgentState) -> AgentState:
    llm = get_llm()
    state["answer"] = llm.invoke(state["query"])
    return state

def run_rag_llm(state: AgentState) -> AgentState:
    answer = run_rag(state["query"], state["retrieved_chunks"])
    state["answer"] = answer
    return state

def build_agent_graph():
    graph = StateGraph(AgentState)

    graph.add_node("route", route_query)
    graph.add_node("general_llm", run_general_llm)
    graph.add_node("rag_llm", run_rag_llm)

    graph.set_entry_point("route")

    graph.add_conditional_edges(
        "route",
        lambda state: state["category"],
        {
            "general": "general_llm",
            "knowledge": "rag_llm",
        },
    )

    graph.set_finish_point("general_llm")
    graph.set_finish_point("rag_llm")

    return graph.compile()