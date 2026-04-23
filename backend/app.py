import os
from langsmith import traceable
from backend.state import ConversationState
from backend.intent import classify_intent
from backend.llm_utils import extract_info, rag_call, lead_capture_node, generate_greeting_node

from langgraph.graph import StateGraph, START, END

os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"
os.environ["LANGCHAIN_PROJECT"] = "autostream-agent"

def route(state: ConversationState):
    if state.get("lead_mode"):
        return "lead_node"

    intent = state.get("intent")

    if intent == "greeting":
        return "respond_greeting"
    elif intent == "inquiry":
        return "rag_node"
    elif intent == "high_intent_lead":
        state["lead_mode"] = True
        return "lead_node"
    else:
        return "respond_greeting"


graph = StateGraph(ConversationState)

graph.add_node("extract_info", extract_info)
graph.add_node("detect_intent", classify_intent)
graph.add_node("rag_node", rag_call)
graph.add_node("lead_node", lead_capture_node)
graph.add_node("respond_greeting", generate_greeting_node)

graph.add_edge(START, "extract_info")
graph.add_edge("extract_info", "detect_intent")

graph.add_conditional_edges(
    "detect_intent",
    route,
    {
        "respond_greeting": "respond_greeting",
        "rag_node": "rag_node",
        "lead_node": "lead_node",
    }
)

graph.add_edge("rag_node", END)
graph.add_edge("lead_node", END)
graph.add_edge("respond_greeting", END)

app = graph.compile()


@traceable(name="autostream-agent-run")
def run_agent(state: ConversationState):
    return app.invoke(state)
