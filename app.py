import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage
from agent import build_graph

# Configure Streamlit page
st.set_page_config(page_title="AutoStream AI Agent", page_icon="🤖", layout="centered")

st.title("AutoStream AI Agent 🤖")
st.markdown("Welcome! I am the AutoStream AI Agent. How can I help you automate your video edits today?")

# Initialize the LangGraph agent graph
@st.cache_resource
def get_graph():
    return build_graph()

graph = get_graph()

# Initialize session state for LangGraph state and message history
if "agent_state" not in st.session_state:
    st.session_state.agent_state = {
        "messages": [],
        "intent": "",
        "name": None,
        "email": None,
        "platform": None,
        "lead_captured": False
    }

# Render conversation history
for msg in st.session_state.agent_state["messages"]:
    if isinstance(msg, HumanMessage):
        with st.chat_message("user"):
            st.markdown(msg.content)
    elif isinstance(msg, AIMessage):
        with st.chat_message("assistant"):
            st.markdown(msg.content)

# Handle user input
user_input = st.chat_input("Type your message here...")

if user_input:
    # 1. Immediately show user's message
    with st.chat_message("user"):
        st.markdown(user_input)

    # 2. Add to state
    st.session_state.agent_state["messages"].append(HumanMessage(content=user_input))

    # 3. Show spinner while agent is thinking
    with st.spinner("AI is thinking..."):
        # 4. Invoke LangGraph
        new_state = graph.invoke(st.session_state.agent_state)
        # 5. Update session state
        st.session_state.agent_state = new_state

    # 6. Extract the latest agent reply
    latest_msg = st.session_state.agent_state["messages"][-1]
    
    # 7. Render agent reply
    if isinstance(latest_msg, AIMessage):
        with st.chat_message("assistant"):
            st.markdown(latest_msg.content)

# Debug view to show the context memory
with st.sidebar:
    st.header("Lead Info (Debug)")
    st.write(f"**Name:** {st.session_state.agent_state['name']}")
    st.write(f"**Email:** {st.session_state.agent_state['email']}")
    st.write(f"**Platform:** {st.session_state.agent_state['platform']}")
    st.write(f"**Captured:** {st.session_state.agent_state['lead_captured']}")
    st.write(f"**Current Intent:** {st.session_state.agent_state['intent']}")

    if st.button("Reset Conversation"):
        st.session_state.agent_state = {
            "messages": [],
            "intent": "",
            "name": None,
            "email": None,
            "platform": None,
            "lead_captured": False
        }
        st.rerun()
