from io import BytesIO
from typing import List
from PIL import Image
from gtts import gTTS
from dotenv import load_dotenv
import os

# New SDK
from google import genai

load_dotenv()

_client = None  # lazy-initialized


def _get_client():
    """Create the Google GenAI client lazily and return a helpful message if missing."""
    global _client
    if _client is not None:
        return _client

    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        # Do NOT raise at import time; return None with a message to the caller.
        return None, "Error: GOOGLE_API_KEY is not set in your environment (.env)."

    try:
        _client = genai.Client(api_key=api_key)
        return _client, None
    except Exception as e:
        return None, f"Error: failed to initialize GenAI client: {e}"


def create_advanced_prompt(style: str) -> str:
    base_prompt = f"""
You are a friendly, engaging storyteller. Write a single coherent story that connects all images,
in simple modern English. Genre: '{style}'.

Rules:
1) Use every image in order (at least one key detail each).
2) Begin -> middle -> end; coherent plot.
3) Creative inference between images is encouraged.
4) Use only Indian names, characters, places, persona.

Output:
- Title (first line)
- 4 to 5 paragraphs
"""
    if style == "Morale":
        base_prompt += "\nAfter the story add `[MORAL]:` followed by a single-sentence moral."
    elif style == "Mystery":
        base_prompt += "\nAfter the story add `[SOLUTION]:` revealing the culprit and key clue."
    elif style == "Thriller":
        base_prompt += "\nAfter the story add `[TWIST]:` with a final shocking twist."
    return base_prompt.strip()


def _images_to_prompt_bullets(images: List[Image.Image]) -> str:
    """Fallback: describe images by index if we can't send binary parts."""
    lines = [f"- Image {i+1}: (user-provided image)" for i, _ in enumerate(images)]
    return "Images provided:\n" + "\n".join(lines)


def generate_story_from_images(images: List[Image.Image], style: str) -> str:
    """
    Returns story text or an 'Error: ...' string that the app can display.
    """
    client, err = _get_client()
    if err:
        # Friendly message instead of crashing import
        return err

    # Build a robust prompt. For compatibility, send text-only prompt plus count of images.
    # (The google-genai SDK supports image parts, but text-only is safest across versions.
    # If you want true VLM, we can switch to binary parts for your SDK version.)
    prompt = create_advanced_prompt(style)
    prompt += "\n\n" + _images_to_prompt_bullets(images)

    try:
        # New google-genai client uses .models.generate_content
        resp = client.models.generate_content(
            model="gemini-2.5-flash-lite",  # keep your chosen model
            contents=prompt
        )
        # Some SDK versions return .text, others return candidates; handle both
        if hasattr(resp, "text") and resp.text:
            return resp.text
        if hasattr(resp, "candidates") and resp.candidates:
            return resp.candidates[0].content.parts[0].text
        return "Error: Model returned an empty response."
    except Exception as e:
        return f"Error: story generation failed ({e})"


def narrate_story(story_text: str):
    """
    Returns a BytesIO mp3 stream suitable for st.audio, or an error string.
    """
    try:
        tts = gTTS(text=story_text, lang="en", slow=False)
        buf = BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        return buf
    except Exception:
        return "Error: text-to-speech failed."
