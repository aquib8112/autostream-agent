import json, os
from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Optional, List
from backend import state
from backend.state import ConversationState

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",  # <-- Must end with /api/v1
    api_key=os.getenv("OPENROUTER_API_KEY"),
    default_headers={
        "HTTP-Referer": "http://localhost:3000", # Required for OpenRouter rankings
        "X-Title": "AutoStream Chatbot",         # Optional
    }
)

def format_history(messages, k=6):
    recent = messages[-k:]
    return "\n".join([f"{m['role']}: {m['content']}" for m in recent])

class LeadInfo(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    platform: Optional[str] = []

lead_schema = LeadInfo.model_json_schema()

def extract_info(state: ConversationState) -> ConversationState:
    message = state["user_message"]
    history = format_history(state.get("messages", []),1)

    prompt = f"""
You are a deterministic information extraction system.

Your task is to COPY exact values from the user message into JSON.

DO NOT generate, infer, or complete missing fields.

Extraction rules:
- name: only if explicitly stated (e.g., "my name is X")
- email: only if exact email string is present
- platform: only exact words present in the message, ONLY EXTRACT SOCIAL MEDIA PLATFORMS THAT YOU HAVE HEARD OF.

Critical constraints:
- If a value is not present → return null
- Do NOT rewrite or normalize values
- Do NOT expand terms (e.g., "tiktoker" ≠ "TikTok")
- Copy text exactly as written

Return ONLY valid JSON.
Last message:
{history}


User message:
{message}
"""

    try:
        res = client.chat.completions.create(
            model="google/gemini-2.5-flash-lite",
            messages=[{"role": "user", "content": prompt}],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "LeadInfo",
                    "strict": True,
                    "schema": LeadInfo.model_json_schema()
                }
            }
        )

        # Use Pydantic's native validation for the response string
        parsed = LeadInfo.model_validate_json(res.choices[0].message.content)

        if parsed.name:
            state["name"] = parsed.name
        if parsed.email:
            state["email"] = parsed.email
        if parsed.platform:
            state["platform"] = parsed.platform

        return state

    except Exception:
        print("Info extraction error. Returning state unchanged.")
        return state


def rag_call(state: ConversationState) -> ConversationState:

    BASE_DIR = os.path.dirname(__file__)
    kb_path = os.path.join(BASE_DIR, "data", "kb.md")
    
    with open(kb_path, "r", encoding="utf-8") as f:
        kb_text = f.read()

    name = state.get("name", "currently unavailable")
    email = state.get("email", "currently unavailable")
    platform = state.get("platform", "currently unavailable")
    history = format_history(state.get("messages", []))

    prompt = f"""
You are a helpful assistant for AutoStream.

Answer the user's question using ONLY the information below.

User details:
- Name: {name}
- Email: {email}
- Platform: {platform}

Conversation history:
{history}

Context:
{kb_text}

User question:
{state["user_message"]}
"""

    try:
        res = client.chat.completions.create(
            model="google/gemini-2.5-flash-lite",
            messages=[{"role": "user", "content": prompt}]
        )

        state["llm_response"] = res.choices[0].message.content
        return state

    except Exception:
        state["llm_response"] = "Sorry, I couldn't process that."
        return state

    

def generate_greeting_node(state: ConversationState) -> ConversationState:
    name = state.get("name", "currently unavailable")
    email = state.get("email", "currently unavailable")
    platform = state.get("platform", "currently unavailable")
    history = format_history(state.get("messages", []))

    prompt = f"""
You are a friendly assistant for AutoStream.

Respond naturally to the user.

Conversation history:
{history}

User details:
- Name: {name}
- Email: {email}
- Platform: {platform}

User message:
{state["user_message"]}
"""

    try:
        res = client.chat.completions.create(
            model="google/gemini-2.5-flash-lite",
            messages=[{"role": "user", "content": prompt}]
        )

        state["llm_response"] = res.choices[0].message.content
        return state

    except Exception:
        state["llm_response"] = "Hello! How can I help you?"
        return state

    

def lead_capture_node(state: ConversationState) -> ConversationState:
    # Enter lead mode
    state["lead_mode"] = True

    name = state.get("name")
    email = state.get("email")
    platform = state.get("platform")

    if not name:
        state["llm_response"] = "Great! Let's get started. What's your name?"
        return state

    if not email:
        state["llm_response"] = "Please share your email."
        return state

    if not platform:
        state["llm_response"] = "Which platform do you create content on? (YouTube, Instagram, etc.)"
        return state

    # All info collected → call tool
    mock_lead_capture(name, email, platform)

    state["lead_mode"] = False

    state["lead_captured"] = {
        "name": name,
        "email": email,
        "platform": platform
    }

    state["llm_response"] = "You're all set. We've captured your details and our team will reach out."

    return state 
    
def mock_lead_capture(name, email, platform):
    print(f"Lead captured successfully: {name}, {email}, {platform}")

        