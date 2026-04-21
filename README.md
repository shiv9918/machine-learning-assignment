# <div align="center">

# <img src="https://img.icons8.com/fluency/96/robot-ai.png" width="60" align="center"> AutoStream AI Agent

### <img src="https://img.icons8.com/fluency/24/rocket.png" width="20"> Social-to-Lead Agentic Workflow
#### Powered by LangGraph + Groq Llama 3.3 70B + WhatsApp Cloud API

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-0.2.50-FF4B2B?style=for-the-badge&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-Llama_3.3-000000?style=for-the-badge&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30.0-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![WhatsApp](https://img.shields.io/badge/WhatsApp-Cloud_API-25D366?style=for-the-badge&logo=whatsapp&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

</div>

---

## <img src="https://img.icons8.com/fluency/24/menu-book.png" width="22"> Table of Contents

- [✨ Overview](#-overview)
- [⚡ Advanced Animated Workflow](#-advanced-animated-workflow)
- [📱 WhatsApp Integration via Webhook](#-whatsapp-integration-via-webhook)
- [🎯 Features](#-features)
- [📦 Project Structure](#-project-structure)
- [🛠 Tech Stack](#-tech-stack)
- [🚀 Quick Start](#-quick-start)
- [📊 System Architecture](#-system-architecture)
- [👨‍💻 About the Developer](#-about-the-developer)

---

## ✨ Overview
- [🎬 Project Demo Video on Google Drive](#-project-demo-video-on-google-drive)

**AutoStream AI Agent** is an intelligent conversational assistant built for a SaaS video editing platform. It automates the entire **social-to-lead pipeline** using a stateful agentic graph, powered by Groq's ultra-fast Llama 3.3 70B LLM.

> 💡 **What makes this special?** This agent uses **LangGraph** — a production-grade graph orchestration framework — to deliver deterministic, debuggable multi-turn conversations that capture qualified leads and integrate seamlessly with **WhatsApp Business Cloud API**.

---

## ⚡ Advanced Animated Workflow

### <img src="https://img.icons8.com/fluency/24/flow-chart.png" width="22"> Agentic State Machine

```mermaid
flowchart TB
    subgraph INPUT["📥 Input Layer"]
        U[User Message]
    end

    subgraph CLASSIFY["🧠 Classify Intent Node"]
        CI[Llama 3.3 70B
        Intent Classifier]
    end

    subgraph ROUTE["🔀 Intent Router"]
        R{Which Intent?}
    end

    subgraph NODES["🎯 Execution Nodes"]
        G[💬 Greeting Node]
        RA[📚 RAG Node
        Knowledge Retrieval]
        LC[📋 Lead Capture Node
        Incremental Extraction]
    end

    subgraph STATE["💾 LangGraph State"]
        S[messages, intent, name, email, platform, lead_captured]
    end

    subgraph OUTPUT["📤 Output Layer"]
        AI[Agent Response]
        CRM[✅ mock_lead_capture Tool]
    end

    U --> CI
    CI --> R
    R -->|greeting| G
    R -->|inquiry| RA
    R -->|high_intent| LC
    G --> AI
    RA --> AI
    LC --> CRM
    LC --> AI

    style INPUT fill:#1e293b,stroke:#3b82f6,stroke-width:3px,color:#fff
    style CLASSIFY fill:#4f46e5,stroke:#6366f1,stroke-width:3px,color:#fff
    style ROUTE fill:#f59e0b,stroke:#d97706,stroke-width:3px,color:#fff
    style NODES fill:#059669,stroke:#10b981,stroke-width:3px,color:#fff
    style STATE fill:#7c3aed,stroke:#8b5cf6,stroke-width:3px,color:#fff
    style OUTPUT fill:#dc2626,stroke:#ef4444,stroke-width:3px,color:#fff
```

### <img src="https://img.icons8.com/fluency/24/data-stream.png" width="22"> Data Flow Animation

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        🌐 USER MESSAGE ARRIVES                          │
│                     "Hi, I want to try the Pro plan!"                   │
└────────────────────────────┬────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  🔮 INTENT CLASSIFIER (Llama 3.3 70B on Groq)                          │
│     Classification: HIGH_INTENT ⚡ (0.3s latency)                       │
└────────────────────────────┬────────────────────────────────────────────┘
                             │
              ┌──────────────┴──────────────┐
              ▼                             ▼
┌─────────────────────────┐    ┌─────────────────────────┐
│  📋 LEAD CAPTURE NODE   │    │  📚 RAG NODE            │
│  Extract: name, email,  │    │  Fetch from             │
│  platform (incremental) │    │  knowledge_base.json    │
└───────────┬─────────────┘    └───────────┬─────────────┘
            │                             │
            └──────────────┬──────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  💾 STATE UPDATE (LangGraph TypedDict)                                  │
│  {messages++, intent: high_intent, name: Shivam, email: ..., platform}  │
└────────────────────────────┬────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  ✅ LEAD CAPTURED → mock_lead_capture() fires → CRM webhook             │
│  "You're all set, Shivam! 🎉"                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## <img src="https://img.icons8.com/fluency/24/whatsapp.png" width="22"> WhatsApp Integration via Webhook

### <img src="https://img.icons8.com/fluency/24/cloud-upload.png" width="22"> Architecture

```mermaid
sequenceDiagram
    participant User as 👤 WhatsApp User
    participant Meta as ☁️ Meta WhatsApp Cloud API
    participant Webhook as 🪝 FastAPI Webhook
    participant Agent as 🤖 AutoStream Agent
    participant CRM as 📊 CRM / Database

    User->>Meta: Sends message on WhatsApp
    Meta->>Webhook: POST /webhook (JSON payload)
    Webhook->>Agent: Extract message + load AgentState
    Agent->>Agent: LangGraph.invoke(state)
    Agent-->>Webhook: Agent response
    Webhook->>Meta: POST /messages (reply text)
    Meta-->>User: Delivers response on WhatsApp
    opt Lead Captured
        Agent->>CRM: mock_lead_capture() → Save lead
    end

    Note over Webhook,CRM: Session state stored in Redis
    Note over Meta,User: End-to-end encrypted channel
```

### <img src="https://img.icons8.com/fluency/24/server.png" width="22"> Webhook Implementation

<details>
<summary><b>🔽 Click to expand: Webhook Setup Steps</b></summary>

#### Step 1: Meta Business Account Setup
- Register a WhatsApp Business phone number via [Meta Developers Portal](https://developers.facebook.com/)
- Obtain a **permanent access token** for the WhatsApp Cloud API
- Note your `PHONE_NUMBER_ID` for sending messages

#### Step 2: Create FastAPI Webhook Endpoint
```python
from fastapi import FastAPI, Request
from langgraph_agent import build_graph, get_agent_state, save_agent_state

app = FastAPI()

# Webhook verification (GET request from Meta)
@app.get("/webhook")
async def verify_webhook(hub_mode: str, hub_verify_token: str, hub_challenge: str):
    if hub_verify_token == os.getenv("WEBHOOK_VERIFY_TOKEN"):
        return int(hub_challenge)
    return "Verification failed", 403

# Incoming message handler (POST request from Meta)
@app.post("/webhook")
async def handle_webhook(request: Request):
    data = await request.json()
    entry = data["entry"][0]
    changes = entry["changes"][0]
    value = changes["value"]
    messages = value.get("messages", [])
    
    for msg in messages:
        sender_id = msg["from"]
        user_text = msg["text"]["body"]
        
        # Load or create agent state for this user
        state = get_agent_state(sender_id)
        state["messages"].append(HumanMessage(content=user_text))
        
        # Run the LangGraph agent
        graph = build_graph()
        new_state = graph.invoke(state)
        
        # Extract agent response
        response_text = new_state["messages"][-1].content
        
        # Save updated state
        save_agent_state(sender_id, new_state)
        
        # Send response back via WhatsApp
        send_whatsapp_message(sender_id, response_text)
    
    return {"status": "ok"}
```

#### Step 3: Send Response via WhatsApp Cloud API
```python
import requests

def send_whatsapp_message(phone_number_id: str, recipient: str, text: str):
    url = f"https://graph.facebook.com/v18.0/{phone_number_id}/messages"
    headers = {
        "Authorization": f"Bearer {os.getenv('WHATSAPP_ACCESS_TOKEN')}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": recipient,
        "type": "text",
        "text": {"body": text}
    }
    response = requests.post(url, json=payload, headers=headers)
    return response.json()
```

#### Step 4: Session State Management (Redis)
```python
import redis
import pickle

redis_client = redis.Redis(host="redis-host", port=6379, db=0)

def get_agent_state(phone_number: str) -> AgentState:
    data = redis_client.get(f"session:{phone_number}")
    if data:
        return pickle.loads(data)
    return default_agent_state()

def save_agent_state(phone_number: str, state: AgentState):
    redis_client.setex(
        f"session:{phone_number}",
        3600,  # 1-hour session expiry
        pickle.dumps(state)
    )
```

#### Step 5: Deploy to Production
| Platform | Use Case | SSL | Free Tier |
|----------|----------|-----|----------|
| 🚂 **Railway** | General hosting | ✅ Auto | Yes |
| ☁️ **Render** | Web services | ✅ Auto | Yes |
| ⚡ **AWS Lambda** | Serverless webhook | ✅ Auto | Pay-per-use |
| 🐳 **Docker** | Self-hosted | Manual | Free |

</details>

---

## 🎯 Features

| # | Feature | Description |
|---|---------|-------------|
| 🧠 | **Intent Classification** | Dynamically routes conversations based on user intent (greeting/inquiry/high-intent) |
| 📖 | **RAG-Based Q&A** | Answers product, pricing, and policy questions using a local knowledge base — zero hallucinations |
| 📋 | **Incremental Lead Capture** | Collects name, email, and platform one field at a time for natural conversation flow |
| 🔁 | **Stateful Conversations** | Maintains conversation context across 5–6+ turns using LangGraph's `add_messages` annotation |
| 🖥️ | **Streamlit Web UI** | Beautiful chat interface with real-time agent responses and a debug sidebar |
| 🚀 | **Fast Inference** | Powered by Groq's Llama 3.3 70B for sub-second response times |
| 🛡️ | **Guarded Tool Execution** | Lead capture tool fires only when all 3 fields are confirmed — no premature execution |
| 📱 | **WhatsApp Integration** | Deploy as a WhatsApp bot via Meta's Cloud API webhook endpoint |

---

## 📦 Project Structure

```
machine-learning-assignment/
│
├── agent.py              # 🧠 Core LangGraph agent: nodes, router, conversation loop
├── app.py                # 🖥️ Streamlit web interface with chat UI
├── tools.py              # 🔧 mock_lead_capture() tool for production simulation
├── knowledge_base.json   # 📚 RAG data source (plans, pricing, features, policies)
├── requirements.txt      # 📋 Python dependencies
├── .env                  # 🔐 API keys (GROQ_API_KEY) — not committed to git
└── README.md             # 📖 Project documentation
```

---

## 🛠 Tech Stack

| Layer | Technology | Version |
|-------|-----------|--------|
| **Language** | Python | 3.9+ |
| **Framework** | LangGraph + LangChain | 0.2.50+ / 0.3.0+ |
| **LLM Provider** | Groq API | Llama 3.3 70B |
| **Web Interface** | Streamlit | 1.30.0+ |
| **Webhook Server** | FastAPI | — |
| **Session Store** | Redis | — |
| **RAG Source** | Local JSON | — |
| **State Management** | TypedDict + `add_messages` | — |
| **Environment** | python-dotenv | 1.0.1 |

---

## 🚀 Quick Start

### ⏱ CLI Mode

```bash
# 1. Clone the repository
git clone https://github.com/shiv9918/machine-learning-assignment.git
cd machine-learning-assignment

# 2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set your Groq API key
echo "GROQ_API_KEY=your_groq_api_key_here" > .env
# Get free key: https://console.groq.com/keys

# 5. Run the agent
python agent.py
```

### 🖥️ Web UI (Streamlit)

```bash
streamlit run app.py
# Opens at http://localhost:8501
```

---

## 📊 System Architecture

### State Machine

```mermaid
stateDiagram-v2
    [*] --> Classify
    Classify --> Greeting : greeting
    Classify --> RAG : inquiry
    Classify --> LeadCapture : high_intent
    Greeting --> [*]
    RAG --> [*]
    LeadCapture --> [*] : lead_captured = true
    
    classDef classify fill:#4f46e5,color:#fff
    classDef greeting fill:#10b981,color:#fff
    classDef rag fill:#3b82f6,color:#fff
    classDef lead fill:#8b5cf6,color:#fff
    
    class Classify classify
    class Greeting greeting
    class RAG rag
    class LeadCapture lead
```

### Key Design Decisions

| Decision | Rationale |
|----------|----------|
| **LangGraph over AutoGen** | Deterministic control flow via directed graph; predictable multi-turn state management |
| **Local JSON for RAG** | Lightweight, no vector DB needed for small knowledge bases |
| **Groq Llama 3.3 70B** | Sub-second latency with high-quality reasoning |
| **Incremental lead capture** | One field at a time feels more natural than demanding all info upfront |
| **Guarded tool execution** | Prevents premature CRM writes before all data is confirmed |

---

## 👨‍💻 About the Developer

<div align="center">

<img src="https://img.icons8.com/fluency/96/user-male-circle.png" width="100">

### **Shivam Mishra**
#### Machine Learning Engineer | AI & Full-Stack Enthusiast

[GitHub](https://github.com/shiv9918) • [LinkedIn](https://linkedin.com/in/shivammishra) • 📧 shivammishra.contact@gmail.com

📍 Gorakhpur, Uttar Pradesh, India

</div>

| 🛠 Skills | Technologies |
|-----------|-------------|
| 🐍 Python | FastAPI, OpenCV, LangChain, LangGraph |
| ⚡ JavaScript | Node.js, Express.js |
| 🤖 ML/AI | Computer Vision, NLP, LLMs, RAG |
| 📊 Data | Power BI, Data Analysis |

---

<div align="center">

### ⭐ If you found this project helpful, give it a star!

**Made with ❤️ by Shivam Mishra** | [View my other projects →](https://github.com/shiv9918?tab=repositories)

</div>


---

### 🎬 Project Demo Video on Google Drive

> Watch the complete project demo video showcasing the AutoStream AI Agent in action:

<div align="center">

[![Google Drive](https://img.icons8.com/color/96/google-drive.png)](https://drive.google.com/file/d/1ChbEJji7lMxjL9p7louqAGC1GLo_Lzm2/view?usp=sharing)

[🎬 Watch Demo Video →](https://drive.google.com/file/d/1ChbEJji7lMxjL9p7louqAGC1GLo_Lzm2/view?usp=sharing)

</div>

---
