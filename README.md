## 🚀 Run Locally

Follow these steps to set up the **AutoStream Agent** on your local machine:

1.  **Clone the repository**
    ```bash
    git clone [https://github.com/](https://github.com/)<your-username>/autostream-agent.git
    cd autostream-agent
    ```

2.  **Create and activate a virtual environment**
    ```bash
    python -m venv venv
    # Windows:
    venv\Scripts\activate
    # Mac/Linux:
    # source venv/bin/activate
    ```

3.  **Install dependencies**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set environment variables**
    Create a `.env` file in the root directory and add your keys:
    ```env
    OPENROUTER_API_KEY=your_api_key_here
    LANGCHAIN_API_KEY=your_langsmith_key
    ```

5.  **Run the backend server**
    ```bash
    uvicorn backend.server:app --reload
    ```

6.  **Open the frontend**
    Simply open the file `docs/index.html` in your preferred web browser to start interacting with the agent.

7.  **Update API URL (Important for Local Dev)**
    By default, the frontend points to the hosted API. To use your local server, open `docs/script.js`, find the URL below, and replace it:
    * **Find:** `https://aquib8112--autostream-backend-serve.modal.run/chat`
    * **Replace with:** `http://localhost:8000/chat`

---

## Architecture Explanation

The system is designed as a modular, state-driven conversational agent using LangGraph to handle multi-step reasoning and decision-making.

At a high level, the frontend (HTML/JS) sends the user message along with the current conversation state to a FastAPI backend. This backend invokes a LangGraph workflow, where each node performs a specific function in the pipeline.

The workflow begins with an information extraction step, which parses structured fields such as name, email, and platform from the user input. Next, an intent classification node categorizes the message into greeting, inquiry, or high-intent lead. Based on this classification, a routing function dynamically directs execution to the appropriate node.

For product-related queries, a RAG node retrieves relevant information from a local knowledge base (kb.md) and generates a grounded response. For casual interactions, a simple response generator is used. When high intent is detected, a lead capture node is triggered, which collects required user details across multiple turns and executes a mock API call once all fields are available.

State is managed using a shared ConversationState object that persists across all nodes. This enables memory retention across multiple turns (messages, extracted fields, and lead status) without relying on external storage.

LangGraph was chosen over a simple sequential pipeline to provide structured control flow, clear node separation, and easier extensibility, avoiding fragile “glue code” logic.


## Why I Chose LangGraph

* **Assignment Requirement:** The assignment explicitly required using **LangChain/LangGraph**, making it the foundational choice for the workflow engine.
* **Natural Extension:** Having existing experience with LangChain made picking up LangGraph a seamless transition rather than starting from scratch.
* **Avoidance of "Glue Code":** A simple while-loop approach would tightly couple the logic, making the system significantly harder to extend or debug.
* **Modular Node Structure:** LangGraph allows structuring the system into clear, independent nodes:
    * **Intent Classification**
    * **Information Extraction**
    * **RAG Response**
    * **Lead Capture**
* **Explicit Routing:** Conditional routing makes the conversation flow explicit and visible rather than hiding it inside deeply nested logic.
* **Observability:** The integration with **LangSmith** provided vital tracing and observability during development, which helped debug state transitions and model outputs in real-time.

---

## How State is Managed

* **Shared State Object:** The system uses a shared `ConversationState` object that is passed between all nodes as the **single source of truth**.
* **Centralized Storage:** The state object tracks everything necessary for the flow:
    * **Conversation History:** All messages exchanged.
    * **Extracted Details:** User name, email, and platform.
    * **Detected Intent:** The current goal of the user.
    * **Control Flags:** Such as `lead_mode`.
    * **Outputs:** `llm_response` and `lead_captured` status.
* **Incremental Updates:** Each node is responsible for updating only its specific fields:
    * `extract_info` → Updates user details.
    * `classify_intent` → Sets the intent.
    * `rag_call` → Generates the final responses.
    * `lead_capture_node` → Handles tool execution for lead collection.
* **The Lead Mode Mechanism:** A key feature is the `lead_mode` flag. Once a user demonstrates high intent, the system locks into lead collection mode. This ensures the agent focuses on gathering missing details instead of wasting resources re-classifying intent every turn.
* **Predictable Design:** This finite-state approach makes the agent predictable, easier to debug, and simple to extend with new features in the future.

## WhatsApp Integration using Webhooks

To integrate this agent with WhatsApp, I would use the WhatsApp Business API (via providers like Twilio or Meta). The integration is based on webhooks, where WhatsApp sends incoming user messages to a backend endpoint.

When a user sends a message on WhatsApp, the API triggers a POST request to a webhook endpoint (e.g., /webhook) in the FastAPI backend. This request contains the user’s message and a unique identifier such as their phone number.

The backend then:
- Retrieves the user’s conversation state (stored in a database or cache like Redis)
 Updates the state with the new message
Passes it through the LangGraph agent (run_agent)
Stores the updated state back

After generating a response, the backend sends the reply back to the user using the WhatsApp API.
