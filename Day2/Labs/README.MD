# Tool-Calling Chatbot — Workshop Lab

A minimal Flask chat app that demonstrates the **MCP + Gemini agentic loop**.

The tools live in a separate **MCP server** (`mcp_server.py`). Your job is to connect
to it from `provider.py` and wire it into the Gemini tool-calling loop.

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

## Setup

**1. Clone the repo and move into it**

```bash
git clone <repo-url>
cd <repo-folder>/Day2/Labs
```

**2. Create and activate a virtual environment (Python 3.10+)**

```bash
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
```

> **Note:** `fastmcp` requires Python 3.10 or later. If `python3 --version` shows 3.9,
> use `python3.11` or `python3.12` to create the venv.

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Add your Gemini API key**

```bash
export GEMINI_API_KEY="your-key-here"   # Windows: set GEMINI_API_KEY=your-key-here
```

---

## Running the MCP server

You can run the MCP server on its own to verify the tools work before touching
`provider.py`. It will wait for MCP messages over stdio — press `Ctrl+C` to stop it.

```bash
python mcp_server.py
```

---

## Running the app

You only need to start one process. `provider.py` launches `mcp_server.py` as a
subprocess automatically on each request — you do not need to start it separately.

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000).  
Every message will error until you complete the exercise below.

---

## Your Task

Open `provider.py`. Find `get_chat_response_async` and implement the three steps
inside the `async with` block.

**Step 1 — Create a Gemini chat session**, passing `tools=[session]`.  
The SDK accepts the MCP `ClientSession` directly and handles the agentic loop automatically.

**Step 2 — Send the user message.**

```python
response = await chat.send_message_async(user_message)
```

**Step 3 — Return** `(response.text, chat.get_history(), [])`.

**Reference:** [Gemini function calling](https://ai.google.dev/gemini-api/docs/function-calling?lang=python)

---

## What to expect

Ask the bot things like:
- *"What's the weather in Tokyo?"*
- *"What time is it in New York?"*
- *"Compare the weather in London and Paris."*
