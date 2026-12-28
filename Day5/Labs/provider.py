# provider.py
# -------------------------------------------------
# Handles all communication with the Gemini API.
# On every turn, relevant context is retrieved from
# the RAG pipeline and injected into the system
# prompt before the model sees the user's message.
# -------------------------------------------------

import os
from google import genai
from google.genai import types
from rag import retrieve

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"

BASE_SYSTEM_PROMPT = """You are a knowledgeable assistant.
Answer the user's question using ONLY the context passages provided below.
If the context does not contain enough information to answer, say so honestly.
Do not invent facts beyond what the context states.

CONTEXT:
{context}
"""


def get_chat_response(history: list, user_message: str) -> tuple[str, list]:
    """
    Retrieve relevant context, then send user_message to Gemini.

    Parameters:
        history      - prior turns: [{"role": "user"|"model", "parts": ["text"]}, ...]
        user_message - the text the user typed in the browser

    Returns:
        (reply_text, updated_history)
    """
    # Retrieve context from the hybrid RAG pipeline.
    context = retrieve(user_message)

    system_prompt = BASE_SYSTEM_PROMPT.format(
        context=context if context else "No relevant context found."
    )

    chat = client.chats.create(
        model=MODEL_NAME,
        history=history,
        config=types.GenerateContentConfig(system_instruction=system_prompt),
    )

    response = chat.send_message(user_message)
    return response.text, chat.get_history()
