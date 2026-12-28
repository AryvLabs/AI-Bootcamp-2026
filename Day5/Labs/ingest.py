"""
ingest.py
─────────────────────────────────────────────────────────────────────────────
Reads every .txt / .md / .pdf file inside ./docs, splits them into chunks,
embeds them with a local sentence-transformer, and persists a Chroma vector
store to ./chroma_db.

Run once (or any time you add new documents):
    python ingest.py
─────────────────────────────────────────────────────────────────────────────
"""

import os
import glob
import shutil

from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# ── Paths ────────────────────────────────────────────────────────────────────
DOCS_DIR    = os.path.join(os.path.dirname(__file__), "docs")
CHROMA_DIR  = os.path.join(os.path.dirname(__file__), "chroma_db")

# ── Embedding model (downloads on first run, cached by HuggingFace) ──────────
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# ── Chunking config ───────────────────────────────────────────────────────────
CHUNK_SIZE    = 512   # characters
CHUNK_OVERLAP = 64


def load_documents(docs_dir: str):
    docs = []
    patterns = {
        "**/*.txt": TextLoader,
        "**/*.md":  TextLoader,
        "**/*.pdf": PyPDFLoader,
    }
    for pattern, Loader in patterns.items():
        for path in glob.glob(os.path.join(docs_dir, pattern), recursive=True):
            print(f"  Loading: {path}")
            loader = Loader(path)
            docs.extend(loader.load())
    return docs


def main():
    print("── Ingestion started ──────────────────────────────────────")

    # 1. Load raw documents
    print(f"\n[1/4] Loading documents from {DOCS_DIR}")
    documents = load_documents(DOCS_DIR)
    if not documents:
        raise FileNotFoundError(f"No .txt / .md / .pdf files found in {DOCS_DIR}")
    print(f"      Loaded {len(documents)} document(s)")

    # 2. Split into chunks
    print(f"\n[2/4] Splitting into chunks (size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(documents)
    print(f"      Produced {len(chunks)} chunks")

    # 3. Embed and persist
    print(f"\n[3/4] Embedding with '{EMBED_MODEL}' and writing to {CHROMA_DIR}")
    if os.path.exists(CHROMA_DIR):
        shutil.rmtree(CHROMA_DIR)   # fresh rebuild on every ingest run

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBED_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DIR,
    )
    print(f"      Stored {vectorstore._collection.count()} vectors")

    # 4. Sanity check
    print("\n[4/4] Sanity check — querying 'deception in warfare'")
    results = vectorstore.similarity_search("deception in warfare", k=2)
    for i, r in enumerate(results, 1):
        snippet = r.page_content[:120].replace("\n", " ")
        print(f"      [{i}] {snippet}…")

    print("\n── Ingestion complete ─────────────────────────────────────")


if __name__ == "__main__":
    main()
