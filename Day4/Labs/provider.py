# provider.py
# -------------------------------------------------
# Connects to the MCP server, discovers its tools,
# and runs a Gemini agentic loop to answer the user.
#
# Observability: every call is traced via OpenTelemetry
# and exported to Langfuse over OTLP/HTTP.
# -------------------------------------------------

import asyncio
import os
import pathlib

from fastmcp import Client
from fastmcp.client.transports import PythonStdioTransport
from google import genai
from google.genai import types

# ── OpenTelemetry setup ────────────────────────────────────────────────────────
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

# Langfuse OTLP endpoint — default is US region.
#   US:  https://us.cloud.langfuse.com/api/public/otel
#   EU:  https://cloud.langfuse.com/api/public/otel
#   JP:  https://jp.cloud.langfuse.com/api/public/otel
LANGFUSE_OTLP_ENDPOINT = os.environ.get(
    "LANGFUSE_OTLP_ENDPOINT",
    "https://us.cloud.langfuse.com/api/public/otel",
)

# Auth: Langfuse secret key as a Bearer token + project ID header.
# Set these in your environment (see .env.example).
_lf_secret_key  = os.environ.get("LANGFUSE_SECRET_KEY", "")
_lf_project_id  = os.environ.get("LANGFUSE_PROJECT_ID", "")

_otlp_headers = {
    "Authorization": f"Bearer {_lf_secret_key}",
    "langfuse-project-id": _lf_project_id,
    # Tells Langfuse to use v4 real-time ingestion (no 10-min delay).
    "x-langfuse-ingestion-version": "4",
}

_exporter = OTLPSpanExporter(
    endpoint=f"{LANGFUSE_OTLP_ENDPOINT}/v1/traces",
    headers=_otlp_headers,
)

_provider = TracerProvider()
_provider.add_span_processor(BatchSpanProcessor(_exporter))
trace.set_tracer_provider(_provider)

tracer = trace.get_tracer("day4-chatbot")
# ── end OTel setup ─────────────────────────────────────────────────────────────


GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL_NAME     = "gemini-helium"
MCP_SCRIPT     = pathlib.Path(__file__).parent / "mcp_server.py"

client = genai.Client(api_key=GEMINI_API_KEY)


def get_chat_response(history: list, user_message: str) -> tuple[str, list, list]:
    """Entry point called by app.py on every message.

    Creates a root OTel span named 'chat' that wraps the entire agentic loop.
    """
    with tracer.start_as_current_span("chat") as span:
        span.set_attribute("langfuse.trace.name", "chat")
        span.set_attribute("gen_ai.system", "google_gemini")
        span.set_attribute("gen_ai.request.model", MODEL_NAME)
        span.set_attribute("user.message", user_message[:500])  # truncate for safety

        reply, tool_log = asyncio.run(_agentic_loop(user_message))

        span.set_attribute("gen_ai.response.text", reply[:500])
        span.set_attribute("tool.calls_count", len(tool_log))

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
        config   = types.GenerateContentConfig(tools=tools)
        tool_log = []
        turn     = 0

        # 3. Agentic loop — runs until Gemini stops calling tools.
        while True:
            turn += 1
            with tracer.start_as_current_span("llm.generate") as llm_span:
                llm_span.set_attribute("gen_ai.request.model", MODEL_NAME)
                llm_span.set_attribute("gen_ai.request.turn", turn)

                response = client.models.generate_content(
                    model=MODEL_NAME, contents=contents, config=config
                )

                # Surface token usage when available.
                usage = getattr(response, "usage_metadata", None)
                if usage:
                    if getattr(usage, "prompt_token_count", None):
                        llm_span.set_attribute("gen_ai.usage.input_tokens",
                                               usage.prompt_token_count)
                    if getattr(usage, "candidates_token_count", None):
                        llm_span.set_attribute("gen_ai.usage.output_tokens",
                                               usage.candidates_token_count)

            contents.append(response.candidates[0].content)

            # Collect tool calls from this response, if any.
            tool_calls = [
                p.function_call
                for p in response.candidates[0].content.parts
                if p.function_call
            ]

            if not tool_calls:
                # No tool calls — we have the final answer.
                return response.text, tool_log

            # 4. Execute each tool and feed results back.
            results = []
            for fc in tool_calls:
                args = dict(fc.args) if fc.args else {}
                with tracer.start_as_current_span("tool.call") as tool_span:
                    tool_span.set_attribute("tool.name", fc.name)
                    tool_span.set_attribute("tool.arguments", str(args))

                    result      = await mcp.call_tool(fc.name, args)
                    result_text = result.content[0].text

                    tool_span.set_attribute("tool.result", result_text[:500])

                tool_log.append({"tool": fc.name, "args": args, "result": result_text})
                results.append(types.Part(
                    function_response=types.FunctionResponse(
                        name=fc.name, response={"result": result_text}
                    )
                ))

            contents.append(types.Content(role="user", parts=results))
