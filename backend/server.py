from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app import run_agent

app = FastAPI()

# THIS is what you're missing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for now, keep it open
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/chat")
def chat(payload: dict):
    state = payload["state"]
    message = payload["message"]

    state["user_message"] = message

    result = run_agent(state)

    state["messages"].append({
        "role": "user",
        "content": message
    })

    state["messages"].append({
        "role": "assistant",
        "content": result["llm_response"]
    })

    return {
        "response": result["llm_response"],
        "state": result
    }