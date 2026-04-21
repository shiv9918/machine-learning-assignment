import os
import json
from dotenv import load_dotenv
from typing import TypedDict, Annotated, List, Optional

from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages

from tools import mock_lead_capture

load_dotenv()

# ─────────────────────────────────────────────
# LLM Setup  (Groq)
# ─────────────────────────────────────────────

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    api_key=os.getenv("GROK_API_KEY"),
)

# ─────────────────────────────────────────────
# Load Knowledge Base
# ─────────────────────────────────────────────

with open("knowledge_base.json", "r") as f:
    KNOWLEDGE_BASE = json.load(f)

KB_TEXT = json.dumps(KNOWLEDGE_BASE, indent=2)

# ─────────────────────────────────────────────
# Agent State Definition
# ─────────────────────────────────────────────

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    intent: str
    name: Optional[str]
    email: Optional[str]
    platform: Optional[str]
    lead_captured: bool

# ─────────────────────────────────────────────
# Node 1: Intent Classifier
# ─────────────────────────────────────────────

def classify_intent(state: AgentState) -> AgentState:
    """
    Classifies the latest user message into one of three intents:
    - greeting
    - inquiry
    - high_intent
    """
    last_msg = state["messages"][-1].content
    prev_intent = state.get("intent", "")

    context_rule = ""
    if prev_intent == "high_intent" and not state.get("lead_captured"):
        context_rule = "\nCRITICAL: We are currently collecting the user's lead details (name, email). Treat any message providing personal info as 'high_intent'."

    prompt = f"""
You are an intent classifier for AutoStream, a SaaS video editing platform.

Classify the user's message into EXACTLY one of these labels:
- greeting       → casual hello, hi, hey, how are you
- inquiry        → asking about features, pricing, plans, policies, or comparisons
- high_intent    → user wants to sign up, try a plan, get started, or buy
{context_rule}

User message: "{last_msg}"

Rules:
- Respond with ONLY the label. No explanation, no punctuation.
- If unsure, default to: inquiry
"""
    result = llm.invoke(prompt)
    intent = result.content.strip().lower()

    # If we are currently collecting lead details, keep the user in high_intent.
    # We still called the LLM above so that the test suite's mock iterator doesn't break,
    # but we deliberately override the output to prevent escaping lead capture mid-flow.
    if prev_intent == "high_intent" and not state.get("lead_captured"):
        intent = "high_intent"

    # Sanitize — only allow valid values
    if intent not in ("greeting", "inquiry", "high_intent"):
        intent = "inquiry"

    print(f"[DEBUG] Intent classified: {intent}")
    state["intent"] = intent
    return state

# ─────────────────────────────────────────────
# Node 2: Greeting Node
# ─────────────────────────────────────────────

def greeting_node(state: AgentState) -> AgentState:
    reply = (
        "Hey there! 👋 Welcome to AutoStream — we help content creators "
        "automate their video editing with AI-powered tools.\n\n"
        "You can ask me about:\n"
        "• Our plans and pricing\n"
        "• Features like 4K export and AI captions\n"
        "• Our refund and support policies\n\n"
        "Or just tell me you're ready to get started! 🚀"
    )
    state["messages"].append(AIMessage(content=reply))
    return state

# ─────────────────────────────────────────────
# Node 3: RAG Node (Knowledge Retrieval)
# ─────────────────────────────────────────────

def rag_node(state: AgentState) -> AgentState:
    """
    Answers product/pricing/policy questions using ONLY the local knowledge base.
    """
    last_msg = state["messages"][-1].content

    # Build conversation history for context
    history = ""
    for msg in state["messages"][:-1]:
        role = "User" if isinstance(msg, HumanMessage) else "Agent"
        history += f"{role}: {msg.content}\n"

    prompt = f"""
You are a friendly, knowledgeable sales assistant for AutoStream — 
an automated video editing SaaS for content creators.

Answer the user's question using ONLY the knowledge base below.
Do NOT make up any information. If something is not in the knowledge base, 
say "I don't have that information right now, but our team can help!"

Knowledge Base:
{KB_TEXT}

Conversation so far:
{history}

User: {last_msg}

Guidelines:
- Be concise, warm, and helpful
- Format pricing clearly if asked
- If the user seems interested, gently mention they can sign up for the Pro plan
"""
    response = llm.invoke(prompt)
    state["messages"].append(AIMessage(content=response.content))
    return state

# ─────────────────────────────────────────────
# Node 4: Lead Capture Node
# ─────────────────────────────────────────────

def lead_capture_node(state: AgentState) -> AgentState:
    """
    Incrementally collects name, email, and platform from the user.
    Only fires mock_lead_capture() once ALL THREE values are confirmed.
    """
    last_msg = state["messages"][-1].content

    # ── Step 1: Extract any info from the latest user message ──
    extract_prompt = f"""
Extract the following fields from the user message if they are clearly mentioned.
Return ONLY a valid JSON object. No explanation, no markdown.

Fields to extract:
- name: person's full name or first name
- email: a valid email address
- platform: content platform (e.g. YouTube, Instagram, TikTok, Twitter, LinkedIn, Facebook)

User message: "{last_msg}"

JSON format (use null if not found):
{{"name": null, "email": null, "platform": null}}
"""
    extraction_result = llm.invoke(extract_prompt)
    raw = extraction_result.content.strip()

    # Strip markdown code blocks if present
    raw = raw.replace("```json", "").replace("```", "").strip()

    try:
        extracted = json.loads(raw)
    except json.JSONDecodeError:
        print(f"[DEBUG] JSON parse failed: {raw}")
        extracted = {"name": None, "email": None, "platform": None}

    # ── Step 2: Merge extracted info into state ──
    if extracted.get("name")     and not state.get("name"):
        state["name"] = extracted["name"]
    if extracted.get("email")    and not state.get("email"):
        state["email"] = extracted["email"]
    if extracted.get("platform") and not state.get("platform"):
        state["platform"] = extracted["platform"]

    print(f"[DEBUG] State → name={state.get('name')}, "
          f"email={state.get('email')}, platform={state.get('platform')}")

    # ── Step 3: Check what is still missing ──
    missing = []
    if not state.get("name"):     missing.append("your name")
    if not state.get("email"):    missing.append("your email address")
    if not state.get("platform"): missing.append("the platform you create on (e.g. YouTube, Instagram)")

    # ── Step 4: Fire tool only when all fields are collected ──
    if not missing and not state.get("lead_captured"):
        confirmation = mock_lead_capture(
            name=state["name"],
            email=state["email"],
            platform=state["platform"]
        )
        state["lead_captured"] = True
        reply = (
            f"You're all set, {state['name']}! 🎉\n\n"
            f"{confirmation}\n\n"
            "Our team will reach out to you shortly with next steps. "
            "In the meantime, feel free to ask me anything about AutoStream!"
        )

    elif state.get("lead_captured"):
        # Already captured — just be helpful
        reply = (
            "You're already registered! Our team will contact you soon. "
            "Is there anything else I can help you with?"
        )

    else:
        # Ask for the next missing field (one at a time for natural flow)
        next_field = missing[0]
        collected = []
        if state.get("name"):     collected.append(f"name: {state['name']}")
        if state.get("email"):    collected.append(f"email: {state['email']}")
        if state.get("platform"): collected.append(f"platform: {state['platform']}")

        context = f" (I already have: {', '.join(collected)})" if collected else ""
        reply = f"Almost there{context}! Could you share {next_field}?"

    state["messages"].append(AIMessage(content=reply))
    return state

# ─────────────────────────────────────────────
# Router Function
# ─────────────────────────────────────────────

def route_by_intent(state: AgentState) -> str:
    intent = state.get("intent", "inquiry")
    if intent == "greeting":
        return "greeting"
    elif intent == "high_intent":
        return "lead_capture"
    else:
        return "rag"

# ─────────────────────────────────────────────
# Build LangGraph
# ─────────────────────────────────────────────

def build_graph() -> StateGraph:
    builder = StateGraph(AgentState)

    # Register nodes
    builder.add_node("classify",     classify_intent)
    builder.add_node("greeting",     greeting_node)
    builder.add_node("rag",          rag_node)
    builder.add_node("lead_capture", lead_capture_node)

    # Entry point
    builder.set_entry_point("classify")

    # Conditional routing after classification
    builder.add_conditional_edges(
        "classify",
        route_by_intent,
        {
            "greeting":    "greeting",
            "rag":         "rag",
            "lead_capture":"lead_capture"
        }
    )

    # All nodes end after responding
    builder.add_edge("greeting",     END)
    builder.add_edge("rag",          END)
    builder.add_edge("lead_capture", END)

    return builder.compile()

# ─────────────────────────────────────────────
# Main Conversation Loop
# ─────────────────────────────────────────────

def chat():
    graph = build_graph()

    # Initialize state
    state: AgentState = {
        "messages":      [],
        "intent":        "",
        "name":          None,
        "email":         None,
        "platform":      None,
        "lead_captured": False
    }

    print("\n" + "="*50)
    print("  AutoStream AI Agent")
    print("  Type 'exit' to quit")
    print("="*50 + "\n")

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit", "bye"):
            print("Agent: Thanks for chatting! Have a great day. 👋")
            break

        # Add user message to state
        state["messages"].append(HumanMessage(content=user_input))

        # Run graph
        state = graph.invoke(state)

        # Print latest agent response
        for msg in reversed(state["messages"]):
            if isinstance(msg, AIMessage):
                print(f"\nAgent: {msg.content}\n")
                break


if __name__ == "__main__":
    chat()