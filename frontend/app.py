import os
import requests
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="AI Chatbot", page_icon="🤖")
st.title("AI Chatbot")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

if prompt := st.chat_input("Type your message..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                res = requests.post(
                    f"{BACKEND_URL}/chat",
                    json={"messages": st.session_state.messages},
                    timeout=60,
                )
                res.raise_for_status()
                reply = res.json()["response"]
            except requests.exceptions.RequestException as e:
                reply = f"Error contacting backend: {e}"

        st.write(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
