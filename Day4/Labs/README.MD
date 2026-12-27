# Tool-Calling Chatbot — Workshop Lab

A minimal Flask chat app that demonstrates the **MCP + Gemini agentic loop**.

The tools live in a separate **MCP server** (`mcp_server.py`). `provider.py` launches
it as a subprocess, discovers its tools, and wires them into the Gemini tool-calling loop.

```
┌─────────────────┐   stdio   ┌────────────────────────┐
│  provider.py    │ ◄───────► │   mcp_server.py         │
│  (Gemini loop)  │           │  get_weather / get_time  │
└─────────────────┘           └────────────────────────┘
        │
        │  HTTP
        ▼
┌─────────────────┐
│    app.py       │
│  (Flask + UI)   │
└─────────────────┘
```

---

## Files

| File | Purpose |
|---|---|
| `app.py` | Flask server — routes and session management |
| `provider.py` | Gemini client — MCP connection and tool-call loop |
| `mcp_server.py` | FastMCP server exposing `get_weather` and `get_time` |
| `templates/index.html` | Chat UI |

---

## Setup

**1. Clone the repo and move into it**

```bash
git clone <repo-url>
cd <repo-folder>/Day2/Labs
```

**2. Create and activate a virtual environment (Python 3.10+)**

```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
```

> `fastmcp` requires Python 3.10 or later. If `python3 --version` shows 3.9, use
> `python3.11` or `python3.12` explicitly: `python3.12 -m venv .venv`.

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Set your Gemini API key**

```bash
export GEMINI_API_KEY="your-key-here"   # Windows: set GEMINI_API_KEY=your-key-here
```

---

## Running the app

You only need to start one process. `provider.py` launches `mcp_server.py` as a
subprocess automatically on each request.

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000) and try:

- *"What's the weather in Tokyo?"*
- *"What time is it in New York?"*
- *"Compare the weather in London and Paris."*

When a tool is called, the UI shows a yellow panel with the tool name, arguments,
and result before the final reply.

---

## How it works

1. `provider.py` starts `mcp_server.py` over stdio using `PythonStdioTransport`.
2. It calls `list_tools()` to discover `get_weather` and `get_time`, then converts
   their JSON Schemas into Gemini `FunctionDeclaration` objects.
3. A loop runs: Gemini replies → if it emits function calls, they are dispatched to
   the MCP server → results are fed back → Gemini replies again → until it returns
   plain text.
4. The app returns the final text plus a `tool_log` list that the UI renders.

---

## MCP tools

| Tool | Argument | Description |
|---|---|---|
| `get_weather` | `city: str` | Returns a weather summary for the city. Supported: London, New York, Tokyo, Sydney, Paris. |
| `get_time` | `timezone: str` | Returns the current local time for an IANA timezone, e.g. `Europe/London`. |

---

## Observability — OpenTelemetry → Langfuse

Every request is traced via OpenTelemetry and exported to [Langfuse](https://langfuse.com) over OTLP/HTTP (US region).

### Span structure

```
chat  (root)
├── llm.generate  (one per agentic loop turn)
└── tool.call     (one per MCP tool invocation)
```

| Span | Key attributes |
|---|---|
| `chat` | `user.message`, `gen_ai.response.text`, `tool.calls_count` |
| `llm.generate` | `gen_ai.request.model`, `gen_ai.request.turn`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` |
| `tool.call` | `tool.name`, `tool.arguments`, `tool.result` |

### Setup

**1. Get your Langfuse credentials**
In your Langfuse project → **Settings → API Keys**, copy the **Secret Key** and **Project ID**.

**2. Set environment variables**

```bash
export GEMINI_API_KEY="your-gemini-key"
export LANGFUSE_SECRET_KEY="sk-lf-..."
export LANGFUSE_PROJECT_ID="your-project-id"
```

See `.env.example` for all available options including overriding the OTLP endpoint region.

**3. Run the app as normal**

```bash
python app.py
```

Traces appear in your Langfuse dashboard under **Tracing** after the first message is sent.
