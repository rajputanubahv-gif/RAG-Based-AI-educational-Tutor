import streamlit as st

st.set_page_config(
    page_title="Settings",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ Settings")

st.subheader("User")

username = st.text_input(
    "Username",
    value=st.session_state.get(
        "username",
        "Guest"
    )
)

if st.button("Save Username"):

    st.session_state.username = username

    st.success("Username Updated")

st.divider()

st.subheader("Retrieval")

top_k = st.slider(

    "Top K Documents",

    1,

    10,

    5

)

st.session_state.top_k = top_k

st.divider()

st.subheader("Model")

model = st.selectbox(
    "Gemini Model",
    [
        "gemini-3.5-flash",
        "gemini-2.5-flash",
        "gemini-2.5-pro"
    ]
)

st.session_state.model = model

st.divider()

st.success("Settings Saved Automatically")