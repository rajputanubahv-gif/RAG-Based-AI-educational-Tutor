import streamlit as st
import os

st.set_page_config(
    page_title="Home",
    page_icon="🏠",
    layout="wide"
)

st.title("🎓 Advanced RAG AI Tutor")

st.markdown(
"""
Welcome to the **Advanced RAG AI Tutor**.

This tutor uses:

- 📚 OpenStax Books
- 🤖 Gemini AI
- 🔍 ChromaDB
- 💾 SQLite
"""
)

st.divider()

subject_path = "data/Subjects"

subjects = []

if os.path.exists(subject_path):

    subjects = [
        folder
        for folder in os.listdir(subject_path)
        if os.path.isdir(os.path.join(subject_path, folder))
    ]

col1, col2 = st.columns(2)

with col1:

    st.metric(
        "Subjects",
        len(subjects)
    )

with col2:

    st.metric(
        "Books",
        sum(
            len(files)
            for _, _, files in os.walk(subject_path)
        )
    )

st.divider()

st.subheader("Available Subjects")

for subject in sorted(subjects):

    st.success(subject)

st.divider()

st.info("Use the left sidebar to navigate through the application.")