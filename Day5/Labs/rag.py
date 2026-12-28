import os
from functools import lru_cache

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever
from langchain_core.documents import Document
from sentence_transformers import CrossEncoder

# ── Paths & model names ───────────────────────────────────────────────────────
CHROMA_DIR     = os.path.join(os.path.dirname(__file__), "chroma_db")
EMBED_MODEL    = "sentence-transformers/all-MiniLM-L6-v2"
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

# ── Retrieval config ──────────────────────────────────────────────────────────
DENSE_K    = 10   # candidates from vector store
BM25_K     = 10   # candidates from BM25
RERANK_TOP = 5    # chunks kept after reranking


# ── Lazy-loaded singletons (initialised once per process) ─────────────────────

@lru_cache(maxsize=1)
def _get_embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(
        model_name=EMBED_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


@lru_cache(maxsize=1)
def _get_vectorstore() -> Chroma:
    if not os.path.exists(CHROMA_DIR):
        raise RuntimeError(
            f"Chroma store not found at '{CHROMA_DIR}'. "
            "Run  python ingest.py  first."
        )
    return Chroma(
        persist_directory=CHROMA_DIR,
        embedding_function=_get_embeddings(),
    )


@lru_cache(maxsize=1)
def _get_all_chunks() -> list[Document]:
    """Pull every document out of the vector store for BM25 indexing."""
    store = _get_vectorstore()
    result = store._collection.get(include=["documents", "metadatas"])
    return [
        Document(page_content=text, metadata=meta)
        for text, meta in zip(result["documents"], result["metadatas"])
    ]


@lru_cache(maxsize=1)
def _get_reranker() -> CrossEncoder:
    return CrossEncoder(RERANKER_MODEL)


# ── Public API ─────────────────────────────────────────────────────────────────

def retrieve(query: str, rerank_top: int = RERANK_TOP) -> str:
    """
    Run hybrid retrieval + reranking and return a single context string
    ready to be injected into the LLM system prompt.

    Steps:
      1. Dense retrieval from Chroma (cosine similarity)
      2. Sparse BM25 retrieval over the same corpus
      3. Reciprocal Rank Fusion via LangChain EnsembleRetriever
      4. CrossEncoder reranking of the fused candidates
      5. Format top-k as a numbered context block
    """
    vectorstore = _get_vectorstore()
    all_chunks  = _get_all_chunks()
    reranker    = _get_reranker()

    # ── 1 & 2: build retrievers ───────────────────────────────────────────────
    dense_retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": DENSE_K},
    )
    bm25_retriever = BM25Retriever.from_documents(all_chunks)
    bm25_retriever.k = BM25_K

    # ── 3: RRF fusion ─────────────────────────────────────────────────────────
    # weights control how much each signal contributes before RRF scoring.
    # 0.5 / 0.5 gives equal footing; adjust if one signal is stronger.
    ensemble = EnsembleRetriever(
        retrievers=[dense_retriever, bm25_retriever],
        weights=[0.5, 0.5],
    )
    fused_docs = ensemble.invoke(query)

    if not fused_docs:
        return ""

    # ── 4: CrossEncoder reranking ─────────────────────────────────────────────
    pairs = [(query, doc.page_content) for doc in fused_docs]
    scores = reranker.predict(pairs)

    ranked = sorted(zip(scores, fused_docs), key=lambda x: x[0], reverse=True)
    top_docs = [doc for _, doc in ranked[:rerank_top]]

    # ── 5: Format ─────────────────────────────────────────────────────────────
    chunks = "\n\n".join(
        f"[{i}] {doc.page_content.strip()}"
        for i, doc in enumerate(top_docs, 1)
    )
    return chunks
