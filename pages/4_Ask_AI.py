"""
pages/4_Ask_AI.py - Week 12: chat with an AI about your data.
"""

import os

import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Ask AI", layout="wide")
require_login()


def find_api_key():
    """Look in an environment variable first, then in .streamlit/secrets.toml."""
    key = os.environ.get("AI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["AI_API_KEY"]
    except Exception:          # no secrets file, or no such key
        return None


#ask for suggested question as example
EXAMPLE_QUESTIONS = [
    "Give me a short summary of this data",
    "Which group has the most rows?",
    "Are there any unusual values?",
    "Are there any duplicate rows?",
]

st.title("Ask AI about your data")
st.caption(f"Provider: {AI_PROVIDER}")

api_key = find_api_key()
if not api_key:
    st.info(
        "This page needs an API key.\n\n"
        "1. Get a free key at console.groq.com (or use an OpenAI key).\n"
        "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
        "3. Paste your key in it, then restart the app."
    )
    st.stop()

conn = connect_database()
df = get_all_records(conn)
conn.close()
if df.empty:
    st.info("The database is empty. Run `python load_data.py` first.")
    st.stop()

if "chat" not in st.session_state:
    st.session_state["chat"] = []

#clear chats
st.sidebar.header("Chat options")
if st.sidebar.button("Clear chat", disabled=not st.session_state["chat"]):
    st.session_state["chat"] = []
    st.rerun()

st.sidebar.subheader("Try asking")
clicked_example = None
for example in EXAMPLE_QUESTIONS:
    if st.sidebar.button(example, use_container_width=True):
        clicked_example = example

#a small preview so you can see what is asked about
with st.expander("Preview of your data"):
    st.write(f"{len(df):,} rows and {len(df.columns)} columns")
    st.dataframe(df.head(10), use_container_width=True)

for message in st.session_state["chat"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

#prompts the user to enter a txt
if not st.session_state["chat"]:
    st.caption("Type a question below or pick an example from the sidebar")

question = st.chat_input("Ask a question about the data")

#if user click on an example quest
if clicked_example:
    question = clicked_example

if question:
    with st.chat_message("user"):
        st.write(question)

    #instead of crashing when bad net, dispplays a mesg
    try:
        with st.spinner("Thinking..."):
            answer = ask_ai(question, df, api_key, st.session_state["chat"])
    except Exception as error:
        st.error(f"The AI could not answer. Please try again.\n\nDetails: {error}")
        
        st.stop()


    with st.chat_message("assistant"):
        st.write(answer)
    st.session_state["chat"] += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]