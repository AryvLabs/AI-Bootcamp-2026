# Gemini RAG Chatbot — Workshop Lab

A Flask chat application that answers questions using a hybrid RAG pipeline backed by the Gemini API.

**Retrieval pipeline:**
- Dense vector search via ChromaDB (`all-MiniLM-L6-v2` embeddings)
- Sparse BM25 search over the same corpus
- Reciprocal Rank Fusion (RRF) to merge both result sets
- Local CrossEncoder reranking (`ms-marco-MiniLM-L-6-v2`) to pick the best passages
- Top-5 passages injected into the Gemini system prompt

---

## Setup

**1. Create and activate a virtual environment**

```bash
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
```

**2. Install dependencies**

```bash
pip install -r requirements.txt
```

**3. Add your Gemini API key**

Get a key from [Google AI Studio](https://aistudio.google.com/app/apikey), then set it as an environment variable:

```bash
export GEMINI_API_KEY="your-key-here"   # Windows: set GEMINI_API_KEY=your-key-here
```

---

## Ingestion

Place any `.txt`, `.md`, or `.pdf` files in the `docs/` folder, then run:

```bash
python ingest.py
```

This chunks the documents, embeds them, and writes the vector store to `chroma_db/`. Re-run any time you add or change documents.

---

## Running the app

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000) in your browser and ask questions about the documents you ingested.

---

## Project structure

```
├── docs/               # Drop source documents here (.txt, .md, .pdf)
├── chroma_db/          # Persisted vector store (created by ingest.py)
├── templates/
│   └── index.html      # Chat UI
├── ingest.py           # Build / rebuild the vector store
├── rag.py              # Hybrid retrieval + reranking pipeline
├── provider.py         # Gemini API calls with RAG context injection
├── app.py              # Flask app and chat session management
└── requirements.txt
```
