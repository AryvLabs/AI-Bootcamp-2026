"""
demo.py — manual agentic loop walkthrough
------------------------------------------
This script does exactly what provider.py does, but wires every step by
hand instead of letting the SDK handle it. Use it to walk through what
the SDK is doing under the hood.

Run it directly:
    python demo.py

It will prompt you for a message, run one turn, print each step, then exit.
"""

import asyncio
import os
import sys

from google import genai
from google.genai import _mcp_utils, types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=GEMINI_API_KEY)

MODEL_NAME = "gemini-helium"

MCP_SERVER_SCRIPT = os.path.join(os.path.dirname(__file__), "..", "mcp_server.py")


async def run(user_message: str) -> None:
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[MCP_SERVER_SCRIPT],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # ── Step 1: Discover what tools the server exposes ──────────────
            # The server advertises its tools over the MCP protocol.
            # list_tools() sends a tools/list request and returns their schemas.
            tools_result = await session.list_tools()
            print("Tools available on the MCP server:")
            for t in tools_result.tools:
                print(f"  • {t.name}: {t.description}")
            print()

            # ── Step 2: Convert MCP schemas → Gemini tool definitions ───────
            # Gemini expects tools in its own format. The SDK helper
            # mcp_to_gemini_tools() translates the MCP JSON Schema into
            # types.FunctionDeclaration objects the model understands.
            tool_definitions = _mcp_utils.mcp_to_gemini_tools(tools_result.tools)

            # ── Step 3: Create a Gemini chat session with those tools ────────
            # Passing tool_definitions tells the model it may call these tools.
            # The model won't call them itself — it returns a function_call
            # object and waits for us to execute it and send the result back.
            chat = client.chats.create(
                model=MODEL_NAME,
                config=types.GenerateContentConfig(
                    tools=tool_definitions,
                    system_instruction=(
                        "You are a helpful assistant. "
                        "Use your tools when the user asks about the weather or the time."
                    ),
                ),
            )

            # ── Step 4: Send the user message ────────────────────────────────
            print(f"User: {user_message}")
            print()
            response = chat.send_message(user_message)

            # ── Step 5: Agentic loop ─────────────────────────────────────────
            # The model may not answer immediately — it might ask us to run
            # one or more tools first. We keep going until it gives us text.
            turn = 0
            while response.function_calls:
                turn += 1
                print(f"── Loop iteration {turn} ──────────────────────────────")

                tool_response_parts = []

                for fc in response.function_calls:
                    # The model picked a tool and filled in the arguments.
                    print(f"  Model wants to call: {fc.name}({dict(fc.args)})")

                    # Execute the tool on the MCP server via tools/call.
                    result = await session.call_tool(fc.name, dict(fc.args))
                    text = result.content[0].text if result.content else ""
                    print(f"  MCP server returned: {text}")
                    print()

                    # Wrap the result in the format the model expects.
                    tool_response_parts.append(
                        types.Part.from_function_response(
                            name=fc.name,
                            response={"result": text},
                        )
                    )

                # Send all tool results back to the model in one message.
                # The model reads them and either calls more tools or answers.
                response = chat.send_message(tool_response_parts)

            # ── Step 6: Final answer ─────────────────────────────────────────
            # No more function_calls — the model has everything it needs.
            print("── Final answer ───────────────────────────────────────────")
            print(f"Assistant: {response.text}")


if __name__ == "__main__":
    message = input("Ask something (weather or time): ").strip()
    if not message:
        message = "What's the weather in Tokyo and what time is it there?"
    asyncio.run(run(message))
