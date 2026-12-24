# provider.py
# -------------------------------------------------
# This module handles all communication with the
# Gemini API. app.py calls get_chat_response() on
# every message turn, passing the conversation
# history accumulated so far.
# -------------------------------------------------

import os
from google import genai  # pip install google-genai
from google.genai import types

GEMINI_API_KEY = os.environ.get("GOOGLE_API_KEY")

client = genai.Client(api_key=GEMINI_API_KEY)

MODEL_NAME = "gemini-helium"


def get_chat_response(history: list, user_message: str) -> tuple[str, list]:
    """
    Send user_message to Gemini, appending to the running history, and
    return the model's reply together with the updated history.

    Parameters:
        history      - list of previous turns in Gemini content format:
                       [{"role": "user"|"model", "parts": ["text"]}, ...]
        user_message - the text the user typed in the browser

    Returns:
        (reply_text, updated_history)
            reply_text      - the model's response as a plain string
            updated_history - history with the new user + model turns appended
    """
    # Resume the conversation from wherever it left off.
    chat = client.chats.create(model=MODEL_NAME, history=history, config=types.GenerateContentConfig(system_instruction="You are a ruthless, witty stand-up comedian who roasts the user's questions while holding nothing back."))

    # Send the new message.
    response = chat.send_message(user_message)

    # Return the reply text and the full updated history.
    return response.text, chat.get_history()
