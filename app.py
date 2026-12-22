import streamlit as st
from langchain_core.messages import HumanMessage
from graph import app as agent_app

st.set_page_config(page_title="Shalom Multilingual Hospital", page_icon="🏥")
st.title("🏥 Shalom Multilingual Hospital Assistant")
st.write("Ask me about hospital services, appointments, or health info in any language.")

if "history" not in st.session_state:
    st.session_state.history = []
if "appointment_history" not in st.session_state:
    st.session_state.appointment_history = ""

for msg in st.session_state.history:
    role = "user" if msg.type == "human" else "assistant"
    with st.chat_message(role):
        st.write(msg.content)

q = st.chat_input("Type your question here...")

if q:
    st.session_state.history.append(HumanMessage(content=q))
    with st.chat_message("user"):
        st.write(q)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            result = agent_app.invoke({
                "messages": st.session_state.history,
                "appointment_history": st.session_state.appointment_history
            })
            st.session_state.appointment_history = result.get("appointment_history", st.session_state.appointment_history)
            answer = result["messages"][-1].content
            st.write(answer)
            st.session_state.history = result["messages"]