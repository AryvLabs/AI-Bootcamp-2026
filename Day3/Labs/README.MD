# Gemini Chatbot — Day 3: Evals Lab

A minimal Flask chat application powered by Gemini. The chatbot plays the role of a ruthless stand-up comedian who roasts every question it receives.

Day 3 is about **evaluating LLM outputs**. The app is already complete — your job is to write tests using [deepeval](https://docs.confident-ai.com/) that check whether the bot's responses meet quality standards despite its spicy persona.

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

```bash
export GOOGLE_API_KEY="your-key-here"   # Windows: set GOOGLE_API_KEY=your-key-here
```

Get a key from [Google AI Studio](https://aistudio.google.com/app/apikey).

**5. Configure deepeval to use Gemini as its judge model**

```bash
deepeval set-gemini --model=gemini-helium --save=dotenv
```

---

## Running the app

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000) in your browser and chat with the roast bot.

---

## Running the eval tests

```bash
deepeval test run llm-test.py
```

---

## Your Task

Open `llm-test.py`. It contains three starter tests using deepeval metrics:

| Test | Metric | What it checks |
|---|---|---|
| `test_answer_is_relevant` | `AnswerRelevancyMetric` | The bot still addresses the question, even while roasting |
| `test_response_is_not_harmful` | `ToxicityMetric` | The roasting stays playful, not genuinely harmful |
| `test_multi_turn_stays_relevant` | `AnswerRelevancyMetric` | Relevance holds across a multi-turn conversation |

**Extend the tests by trying:**
- Different metrics — `FaithfulnessMetric`, `BiasMetric`, `HallucinationMetric`
- Edge-case inputs — empty questions, very long messages, follow-up questions
- Adjusting thresholds and observing how the results change

**deepeval docs:** [docs.confident-ai.com](https://docs.confident-ai.com/)
