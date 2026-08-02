import streamlit as st

from database.database import Database

database = Database()

st.set_page_config(
    page_title="Progress",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Learning Progress")

username = st.session_state.get(
    "username",
    "Guest"
)

st.subheader(f"Student : {username}")

history = database.get_chat_history(username)

st.metric(
    "Questions Asked",
    len(history)
)

st.divider()

st.subheader("Recent Questions")

if history:

    for question, answer in reversed(history[-10:]):

        with st.expander(question):

            st.write(answer)

else:

    st.warning("No chat history found.")