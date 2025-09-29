import streamlit as st
from PIL import Image
from story_generator import generate_story_from_images, narrate_story

st.set_page_config(page_title="AI Story Generator", page_icon="📖")
st.title("📖 AI Story Generator from Images")
st.markdown("Upload 1–10 images, choose a style, and let AI write and narrate your story.")

with st.sidebar:
    st.header("Controls")

    uploaded_files = st.file_uploader(
        "Upload your images…",
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=True
    )

    story_style = st.selectbox(
        "Choose a story style",
        ("Comedy", "Thriller", "Fairy Tale", "Sci-Fi", "Mystery", "Adventure", "Morale")
    )

    generate_button = st.button("Generate Story and Narration", type="primary")

if generate_button:
    if not uploaded_files:
        st.warning("Please upload at least 1 image.")
    elif len(uploaded_files) > 10:
        st.warning("Please upload a maximum of 10 images.")
    else:
        with st.spinner("The AI is writing and narrating your story…"):
            try:
                pil_images = [Image.open(f) for f in uploaded_files]

                st.subheader("Your Visual Inspiration")
                cols = st.columns(min(len(pil_images), 4))
                for i, img in enumerate(pil_images):
                    with cols[i % len(cols)]:
                        st.image(img, use_container_width=True)

                story_text = generate_story_from_images(pil_images, story_style)

                if isinstance(story_text, str) and story_text.startswith("Error:"):
                    st.error(story_text)
                else:
                    st.subheader(f"Your {story_style} Story")
                    st.success(story_text)

                    st.subheader("Listen to your Story")
                    audio = narrate_story(story_text)
                    if hasattr(audio, "read"):
                        st.audio(audio, format="audio/mp3")
                    else:
                        st.warning(str(audio))

            except Exception as e:
                st.error(f"An application error occurred: {e}")
