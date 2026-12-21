# provider.py
# -------------------------------------------------
# This module handles all communication with the
# Gemini API. app.py calls get_chat_response() on
# every message turn, passing the conversation
# history accumulated so far.
# -------------------------------------------------

import os
import google.generativeai as genai  # pip install google-generativeai

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

MODEL_NAME = "gemini-2.0-flash"


def get_chat_response(history: list, user_message: str) -> tuple[str, list]:
    """
    Send user_message to Gemini and return the model's reply along with
    the updated conversation history.

    Parameters:
        history      - list of previous turns (start with an empty list [])
        user_message - the text the user typed in the browser

    Returns:
        (reply_text, updated_history)
            reply_text      - the model's response as a plain string
            updated_history - history with the new turns appended
    """
    # TODO: implement this function using the Gemini Python SDK.
    # https://ai.google.dev/gemini-api/docs
    raise NotImplementedError
