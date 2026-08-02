import streamlit as st
import base64
import io

from backend.retrieval.retriever import Retriever
from backend.llm.response_generator import ResponseGenerator
from database.database import Database
# -----------------------------
# Initialize Components
# -----------------------------

retriever = Retriever()

generator = ResponseGenerator()

database = Database()
st.set_page_config(
    page_title="AI Tutor Chat",
    page_icon="💬",
    layout="wide"
)
st.title("💬 AI Tutor Chat")

st.write(
    "Ask any question from your knowledge base."
)
# Initialize session state defaults
if "username" not in st.session_state:
    st.session_state.username = "Guest"

if "messages" not in st.session_state:
    st.session_state.messages = []

if "top_k" not in st.session_state:
    st.session_state.top_k = 5

if "model" not in st.session_state:
    st.session_state.model = "gemini-3.5-flash"

if "image_model" not in st.session_state:
    st.session_state.image_model = "gemini-3.1-flash-image"

if "retrieved_docs" not in st.session_state:
    st.session_state.retrieved_docs = []
# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:

    st.header("⚙️ Settings")

    st.markdown("---")

    st.write(f"**User:** {st.session_state.username}")

    st.markdown("---")

    # -------------------------
    # Subject Selection
    # -------------------------

    subjects = [
        "All Subjects",
        "Anthropology",
        "Astronomy",
        "Biology",
        "Chemistry",
        "Computer Science",
        "Economics",
        "Geography",
        "History",
        "Mathematics",
        "Philosophy",
        "Physics",
        "Physiology",
        "Political Science",
        "Psychology",
        "Sociology"
    ]

    selected_subject = st.selectbox(
        "Choose Subject",
        subjects
    )

    # -------------------------
    # Retrieval Settings
    # -------------------------

    top_k = st.slider(
        "Top K Retrieval",
        min_value=1,
        max_value=10,
        value=5
    )

    # -------------------------
    # Image Generation Settings
    # -------------------------

    st.markdown("---")

    st.session_state.want_image = st.checkbox("Generate image for answer", value=False)

    image_size = st.selectbox(
        "Image size",
        ["256x256", "512x512", "1024x1024"],
        index=1
    )

    st.session_state.image_model = st.selectbox(
        "Image model",
        [
            "gemini-3.1-flash-image",
            "gemini-2.5-flash-image"
        ],
        index=0
    )

    st.caption(
        f"Using Gemini text model: `{st.session_state.model}`. "
        f"Using Gemini image model: `{st.session_state.image_model}`."
    )

    if st.session_state.want_image and "flash" not in st.session_state.model:
        st.warning(
            "Image generation requires a Gemini Flash model. "
            "Switch to `gemini-3.5-flash` or `gemini-2.5-flash` in Settings."
        )

    # -------------------------
    # Clear Chat
    # -------------------------

    if st.button("🗑 Clear Chat"):
        st.session_state.messages = []
        st.session_state.retrieved_docs = []

        st.rerun()
# --------------------------------------------------
# Display Chat History
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])
# --------------------------------------------------
# User Input
# --------------------------------------------------

user_question = st.chat_input(
    "Ask a question..."
)
if user_question:

    # Save User Message
    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_question
        }
    )

    # Display User Message
    with st.chat_message("user"):

        st.markdown(user_question)

    with st.chat_message("assistant"):

        response_placeholder = st.empty()

        response_placeholder.markdown("⏳ Thinking...")
    try:

        # ----------------------------------
        # Retrieve Relevant Documents
        # ----------------------------------

        retrieved_docs = retriever.retrieve(
    query=user_question,
    top_k=top_k,
    subject=None if selected_subject == "All Subjects" else selected_subject
)
        # persist retrieved docs so other UI blocks can access them
        st.session_state.retrieved_docs = retrieved_docs
        # ----------------------------------
        # Optionally generate images
        # ----------------------------------
        if st.session_state.get("want_image", False):
            try:
                images = generator.llm.generate_image(
                    user_question,
                    size=image_size,
                    n=1,
                    model=st.session_state.image_model,
                )

                # Display generated images inside the assistant message
                for img in images:
                    if isinstance(img, str) and img.startswith("http"):
                        response_placeholder.image(img)
                    else:
                        try:
                            img_bytes = base64.b64decode(img)
                            response_placeholder.image(io.BytesIO(img_bytes))
                        except Exception:
                            response_placeholder.write("(Image returned but couldn't be displayed)")

            except Exception as ie:
                response_placeholder.write(f"⚠️ Image generation error: {str(ie)}")
        # ----------------------------------
        # Generate AI Response
        # ----------------------------------

        answer = generator.generate(
            question=user_question,
            documents=retrieved_docs,
            model=st.session_state.model,
        )

        # ----------------------------------
        # Update Placeholder
        # ----------------------------------

        response_placeholder.markdown(answer)

        # ----------------------------------
        # Save Assistant Message
        # ----------------------------------

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer
            }
        )

        # ----------------------------------
        # Save Chat in Database
        # ----------------------------------

        database.save_chat(
            username=st.session_state.username,
            question=user_question,
            answer=answer
        )

    except Exception as e:

        error_message = f"❌ Error: {str(e)}"

        response_placeholder.error(error_message)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": error_message
            }
        )

# ----------------------------------
# Show Retrieved Sources
# ----------------------------------

with st.expander("📚 Retrieved Sources"):
    retrieved_docs = st.session_state.get("retrieved_docs", [])

    if not retrieved_docs:
        st.info("No retrieved documents to show.")
    else:
        # Chroma query returns a dict with lists under keys like 'documents' and 'metadatas'
        if isinstance(retrieved_docs, dict) and "documents" in retrieved_docs:
            docs_list = retrieved_docs.get("documents", [])
            metas_list = retrieved_docs.get("metadatas", [])

            # Chroma returns lists-of-lists for batch queries; take first batch
            documents = docs_list[0] if docs_list and isinstance(docs_list[0], list) else docs_list
            metadatas = metas_list[0] if metas_list and isinstance(metas_list[0], list) else metas_list

            for index, (doc_text, metadata) in enumerate(zip(documents, metadatas), start=1):
                st.markdown(f"### Source {index}")
                st.write(f"**Subject:** {metadata.get('subject','Unknown')}")
                st.write(f"**File:** {metadata.get('file_name','Unknown')}")
                st.write(f"**Chunk ID:** {metadata.get('chunk_id','N/A')}")
                st.text(str(doc_text)[:800] + "...")

        else:
            # Handle list of LangChain Document objects, plain strings, or tuples
            for index, doc in enumerate(retrieved_docs, start=1):
                st.markdown(f"### Source {index}")

                if hasattr(doc, "metadata") and hasattr(doc, "page_content"):
                    metadata = doc.metadata
                    text = doc.page_content
                elif isinstance(doc, dict):
                    metadata = doc.get("metadata", {})
                    text = doc.get("page_content", str(doc))
                elif isinstance(doc, (list, tuple)) and len(doc) >= 2:
                    text = doc[0]
                    metadata = doc[1] if isinstance(doc[1], dict) else {}
                else:
                    text = str(doc)
                    metadata = {}

                st.write(f"**Subject:** {metadata.get('subject','Unknown')}")
                st.write(f"**File:** {metadata.get('file_name','Unknown')}")
                st.write(f"**Chunk ID:** {metadata.get('chunk_id','N/A')}")
                st.text(text[:800] + "...")
st.divider()

col1, col2 = st.columns(2)

with col1:

    if st.button("🔄 Regenerate Response"):

        st.info(
            "Ask the same question again to generate a new response."
        )

with col2:

    if st.button("🗑 Clear Conversation"):

        st.session_state.messages = []

        st.rerun()
st.divider()

st.caption(
    "Advanced RAG AI Tutor • Powered by Gemini + ChromaDB + Streamlit"
)