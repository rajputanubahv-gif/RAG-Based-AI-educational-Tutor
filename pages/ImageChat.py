import streamlit as st
import base64
import io

from backend.llm.gemini_client import GeminiClient

st.set_page_config(
    page_title="Image Generator",
    page_icon="🖼️",
    layout="wide"
)

st.title("🖼️ Gemini Image Generator")
st.write(
    "Generate images directly using Gemini Flash models. This page is separate from the main chat page."
)

if "image_model" not in st.session_state:
    st.session_state.image_model = "gemini-3.5-flash"

if "generated_images" not in st.session_state:
    st.session_state.generated_images = []

if "image_prompt" not in st.session_state:
    st.session_state.image_prompt = ""

with st.sidebar:
    st.header("Image Settings")
    st.markdown("---")

    st.session_state.image_model = st.selectbox(
        "Gemini Image Model",
        [
            "gemini-3.1-flash-image",
            "gemini-2.5-flash-image"
        ],
        index=0
    )

    image_size = st.selectbox(
        "Image Size",
        ["256x256", "512x512", "1024x1024"],
        index=1
    )

    if st.button("Clear History"):
        st.session_state.generated_images = []
        st.session_state.image_prompt = ""
        st.rerun()

st.subheader("Prompt")
image_prompt = st.text_area(
    "Describe the image you want to generate.",
    value=st.session_state.image_prompt,
    height=140,
)

if st.button("Generate Image"):
    if not image_prompt.strip():
        st.warning("Please enter an image prompt before generating.")
    else:
        st.session_state.image_prompt = image_prompt
        client = GeminiClient()
        try:
            with st.spinner("Generating image..."):
                results = client.generate_image(
                    prompt=image_prompt,
                    size=image_size,
                    n=1,
                    model=st.session_state.image_model,
                )

            if not results:
                st.error("No images were returned. Check your prompt and model permissions.")
            else:
                st.session_state.generated_images = results
        except Exception as exc:
            st.error(f"Image generation failed: {exc}")

if st.session_state.generated_images:
    st.subheader("Generated Image")
    for idx, item in enumerate(st.session_state.generated_images, start=1):
        if isinstance(item, str) and item.startswith("http"):
            st.image(item, caption=f"Image {idx}")
        else:
            try:
                image_bytes = base64.b64decode(item)
                st.image(io.BytesIO(image_bytes), caption=f"Image {idx}")
            except Exception:
                st.write(f"Image {idx} could not be displayed.")

st.markdown("---")
st.caption(
    "Use `gemini-3.5-flash` or `gemini-2.5-flash` for best Gemini Flash image generation results."
)
