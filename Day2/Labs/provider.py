# provider.py
# -------------------------------------------------
# Handles all communication with the Gemini API.
# app.py calls get_chat_response() on every turn.
#
# Today's goal: connect to the MCP server and use
# its tools inside the Gemini agentic loop.
# -------------------------------------------------

import asyncio
import os
import sys

from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=GEMINI_API_KEY)

MODEL_NAME = "gemini-helium"

# Path to the MCP server script, sitting next to this file.
MCP_SERVER_SCRIPT = os.path.join(os.path.dirname(__file__), "mcp_server.py")


async def get_chat_response_async(
    history: list, user_message: str
) -> tuple[str, list, list[dict]]:
    """
    Connect to the MCP server, send user_message to Gemini with the
    server's tools available, and return the result.

    Parameters:
        history      - previous turns in Gemini content format
        user_message - the text the user typed in the browser

    Returns:
        (reply_text, updated_history, tool_log)
            reply_text      - the model's final response as a plain string
            updated_history - full history including the new turns
            tool_log        - empty list (the SDK handles the loop internally)
    """
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[MCP_SERVER_SCRIPT],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # TODO: implement the three steps below.
            #
            # 1. Create a Gemini chat session, passing `tools=[session]`.
            #    The SDK accepts the MCP ClientSession directly — it lists
            #    the server's tools and runs the agentic loop automatically.
            #
            # 2. Send the user message:
            #        response = await chat.send_message_async(user_message)
            #
            # 3. Return (response.text, chat.get_history(), []).
            #
            # Gemini + MCP docs:
            # https://ai.google.dev/gemini-api/docs/function-calling?lang=python

            raise NotImplementedError


def get_chat_response(
    history: list, user_message: str
) -> tuple[str, list, list[dict]]:
    """Synchronous wrapper — called by app.py."""
    return asyncio.run(get_chat_response_async(history, user_message))
