import pickle
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever

from src.config import (
    DB_DIR,
    CHUNKS_PATH,
    COLLECTION_NAME,
    TOP_K,
    ENSEMBLE_WEIGHTS,
)

def get_hybrid_retriever():
    if not DB_DIR.exists() or not CHUNKS_PATH.exists():
        raise FileNotFoundError(
            "Index not found. Run `python -m src.ingest` first to build the database."
        )

    embeddings = FastEmbedEmbeddings()
    client = QdrantClient(path=str(DB_DIR))
    vectorstore = QdrantVectorStore(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding=embeddings,
    )
    dense_retriever = vectorstore.as_retriever(search_kwargs={"k": TOP_K})

    with open(CHUNKS_PATH, "rb") as f:
        chunks = pickle.load(f)

    bm25_retriever = BM25Retriever.from_documents(chunks)
    bm25_retriever.k = TOP_K

    return EnsembleRetriever(
        retrievers=[dense_retriever, bm25_retriever],
        weights=ENSEMBLE_WEIGHTS,
    )