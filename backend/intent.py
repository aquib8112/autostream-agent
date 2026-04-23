import json, os
from openai import OpenAI
from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel
from backend.state import ConversationState

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1", 
    api_key=os.getenv("OPENROUTER_API_KEY"),
    default_headers={
        "HTTP-Referer": "http://localhost:3000",
        "X-Title": "AutoStream Chatbot",         
    }
)


class IntentOutput(BaseModel):
    possible_intent: Literal["greeting", "inquiry", "high_intent_lead"]


# Convert schema once
intent_schema = IntentOutput.model_json_schema()


def classify_intent(state: ConversationState) -> ConversationState:
    user_message = state["user_message"]

    prompt = f"""
You are an intent classification system for a SaaS chatbot called AutoStream.

Classify the user's message into exactly ONE of these:
- greeting
- inquiry
- high_intent_lead

Definitions:
- greeting: hello, hi, introductions, casual talk
- inquiry: asking about pricing, features, plans, policies
- high_intent_lead: wants to try, buy, sign up, or shows strong interest

Rules:
- If message contains both greeting and question → inquiry
- If message shows buying intent → high_intent_lead
- Output ONLY JSON

User message:
{user_message}
"""

    try:
        res = client.chat.completions.create(
            model="google/gemini-2.5-flash-lite",
            messages=[{"role": "user", "content": prompt}],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "IntentOutput",
                    "strict": True,
                    "schema": IntentOutput.model_json_schema() # Using Pydantic's schema generator
                }
            }
        )

        # OpenRouter/OpenAI returns the string in .content
        if isinstance(res, str):
            raw_content = res
        else:
            raw_content = res.choices[0].message.content
        parsed = IntentOutput.model_validate_json(raw_content)

        state["intent"] = parsed.possible_intent
        return state
    
    except Exception as e:
        # fallback → safest default
        print("Intent classification error:", e)
        state["intent"] = "inquiry"
        return state