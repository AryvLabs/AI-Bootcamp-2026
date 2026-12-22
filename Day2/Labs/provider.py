# provider.py
# -------------------------------------------------
# Connects to the MCP server, discovers its tools,
# and runs a Gemini agentic loop to answer the user.
# -------------------------------------------------

import asyncio
import os
import pathlib

from fastmcp import Client
from fastmcp.client.transports import PythonStdioTransport
from google import genai
from google.genai import types

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL_NAME = "gemini-helium"
MCP_SCRIPT = pathlib.Path(__file__).parent / "mcp_server.py"

client = genai.Client(api_key=GEMINI_API_KEY)


def get_chat_response(history: list, user_message: str) -> tuple[str, list, list]:
    """Entry point called by app.py on every message."""
    reply, tool_log = asyncio.run(_agentic_loop(user_message))
    return reply, [], tool_log


async def _agentic_loop(user_message: str) -> tuple[str, list]:
    async with Client(PythonStdioTransport(MCP_SCRIPT)) as mcp:

        # 1. Discover tools from the MCP server.
        mcp_tools = await mcp.list_tools()
        tools = [types.Tool(function_declarations=[
            types.FunctionDeclaration(
                name=t.name,
                description=t.description or "",
                parameters_json_schema=t.input_schema,
            )
            for t in mcp_tools
        ])]

        # 2. Start with just the user message.
        contents = [types.Content(role="user", parts=[types.Part(text=user_message)])]
        config = types.GenerateContentConfig(tools=tools)
        tool_log = []

        # 3. Agentic loop — runs until Gemini stops calling tools.
        while True:
            response = client.models.generate_content(
                model=MODEL_NAME, contents=contents, config=config
            )
            contents.append(response.candidates[0].content)

            # Collect tool calls from this response, if any.
            tool_calls = [p.function_call for p in response.candidates[0].content.parts if p.function_call]

            if not tool_calls:
                # No tool calls — we have the final answer.
                return response.text, tool_log

            # 4. Execute each tool and feed results back.
            results = []
            for fc in tool_calls:
                args = dict(fc.args) if fc.args else {}
                result = await mcp.call_tool(fc.name, args)
                result_text = result.content[0].text
                tool_log.append({"tool": fc.name, "args": args, "result": result_text})
                results.append(types.Part(
                    function_response=types.FunctionResponse(
                        name=fc.name, response={"result": result_text}
                    )
                ))

            contents.append(types.Content(role="user", parts=results))
