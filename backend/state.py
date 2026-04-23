from typing import TypedDict, List, Optional

class ConversationState(TypedDict):
    """
    Represents the state of the conversation for LangGraph.
    This TypedDict defines the structure of the state that will be passed
    between nodes in the agentic workflow.
    """
    
    messages: List[dict]
    user_message: str
    llm_response: Optional[str]

    intent: Optional[str]

    name: Optional[str]
    email: Optional[str]
    platform: Optional[str]

    lead_mode: bool

    lead_captured: Optional[dict]

    retrieved_content: Optional[str]