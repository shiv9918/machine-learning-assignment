# Social-to-Lead Agentic Workflow
**Company:** ServiceHive | **Product:** Inflx  
**Built for:** AutoStream — AI-powered video editing SaaS

---

## How to Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/your-username/social-to-lead-agent.git
cd social-to-lead-agent
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate      # Mac/Linux
venv\Scripts\activate         # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Add your API key
Create a `.env` file in the root directory:
```
GOOGLE_API_KEY=your_gemini_api_key_here
```
Get a free key at: https://aistudio.google.com

### 5. Run the agent
```bash
python agent.py
```

---

## Architecture Explanation

This agent is built using **LangGraph** — a stateful graph orchestration framework built on top of LangChain. LangGraph was chosen over AutoGen because it provides explicit, deterministic control flow via a directed graph, making multi-turn state management predictable and debuggable. Each conversation turn flows through a `classify` node that identifies user intent using Gemini 1.5 Flash, then conditionally routes to one of three specialized nodes: `greeting`, `rag`, or `lead_capture`.

State is managed using a typed `AgentState` TypedDict with LangGraph's `add_messages` annotation, which appends new messages to the conversation history across turns without overwriting prior context — giving the agent memory across 5–6+ turns. The RAG node reads pricing, features, and policies from a local `knowledge_base.json` file and instructs the LLM to answer only from that source, preventing hallucination. The lead capture node uses an LLM extraction sub-call to parse name, email, and platform from natural language — incrementally updating state and asking for only one missing field at a time. The `mock_lead_capture()` tool fires only when all three fields are confirmed in state, preventing premature tool execution.

---

## WhatsApp Deployment via Webhooks

To integrate this agent with WhatsApp:

1. **Set up Meta Business account** — register a WhatsApp Business phone number via Meta Developers portal and obtain a permanent access token.

2. **Create a webhook endpoint** — build a FastAPI route (`POST /webhook`) that receives incoming message payloads from Meta's WhatsApp Cloud API. Verify the webhook with a `GET /webhook` endpoint that echoes the `hub.challenge` parameter.

3. **Session state management** — store each user's `AgentState` in Redis or a database, keyed by their WhatsApp phone number. On each incoming message, load their state, append the new message, run `graph.invoke(state)`, and save the updated state back.

4. **Send response** — after invoking the graph, extract the latest `AIMessage` and POST it back to the user via:
```
   POST https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages
```
   with the recipient's number and the agent's reply text as the body.

5. **Deploy** — host the FastAPI app on a public HTTPS endpoint (e.g., Railway, Render, or AWS Lambda) since Meta requires a publicly accessible webhook URL.

---

## Project Structure

```
social-to-lead-agent/
├── agent.py            # Core agent logic, LangGraph graph, conversation loop
├── tools.py            # mock_lead_capture() tool
├── knowledge_base.json # RAG data source (pricing, features, policies)
├── requirements.txt    # Python dependencies
├── .env                # API keys (not committed to git)
└── README.md           # This file
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.9+ |
| Framework | LangGraph + LangChain |
| LLM | Gemini 1.5 Flash |
| RAG source | Local JSON file |
| State | LangGraph TypedDict + add_messages |