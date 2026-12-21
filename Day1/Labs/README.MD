# Gemini Chatbot — Workshop Lab

A minimal Flask chat application that connects to the Gemini API.  
`app.py` and the UI are already written. Your job is to implement `provider.py`.

---

## Setup

**1. Clone the repo and move into it**

```bash
git clone <repo-url>
cd <repo-folder>
```

**2. Create and activate a virtual environment**

```bash
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Add your Gemini API key**

Get a key from [Google AI Studio](https://aistudio.google.com/app/apikey), then set it as an environment variable:

```bash
export GEMINI_API_KEY="your-key-here"   # Windows: set GEMINI_API_KEY=your-key-here
```

---

## Running the app

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000) in your browser.

The chat UI loads but every message will error until you complete the exercise below.

---

## Your Task

Open `provider.py`. You will find one function:

```python
def get_chat_response(history: list, user_message: str) -> tuple[str, list]:
```

Implement it using the Gemini Python SDK.

**Where to start:** [Gemini API Python quickstart](https://ai.google.dev/gemini-api/docs/quickstart?lang=python)

**What the function must do:**
- Accept the conversation history and the latest user message.
- Call the Gemini API.
- Return the model's reply as a string, and the updated conversation history as a list.

The function signature and return type are your spec. Everything else is up to you.
