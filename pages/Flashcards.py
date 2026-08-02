import streamlit as st

from backend.tutor.flashcards import FlashcardGenerator
flashcard_generator = FlashcardGenerator()

st.set_page_config(
    page_title="Flashcards",
    page_icon="🧠",
    layout="wide"
)
st.title("🧠 Flashcards")

st.write(
    "Generate flashcards from your knowledge base."
)
subjects = [

    "Biology",
    "Chemistry",
    "Physics",
    "Mathematics",
    "Computer Science",
    "History",
    "Geography",
    "Psychology",
    "Philosophy",
    "Economics"

]

selected_subject = st.selectbox(
    "Select Subject",
    subjects
)
topic = st.text_input(
    "Topic"
)
num_cards = st.slider(

    "Number of Flashcards",

    min_value=5,

    max_value=20,

    value=10

)
if st.button("Generate Flashcards"):

    with st.spinner("Generating..."):

        flashcards = flashcard_generator.generate_flashcards(

            subject=selected_subject,

            topic=topic,

            num_cards=num_cards

        )

        st.session_state.flashcards = flashcards
if "flashcards" in st.session_state:

    st.subheader("Flashcards")

    flashcards = st.session_state.flashcards

    if isinstance(flashcards, str):
        st.write(flashcards)

    elif isinstance(flashcards, list):
        for i, card in enumerate(flashcards, start=1):
            with st.expander(f"Flashcard {i}"):
                question = card.get("question") if isinstance(card, dict) else None
                answer = card.get("answer") if isinstance(card, dict) else None

                if question:
                    st.markdown(f"### ❓ {question}")
                else:
                    st.write(str(card))

                if answer:
                    st.markdown(f"### ✅ {answer}")
    else:
        st.write(str(flashcards))

st.divider()

st.caption(
    "Generated using Gemini AI"
)