import pickle
import warnings
warnings.filterwarnings("ignore")

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams

from src.config import (
    PDF_PATH,
    DB_DIR,
    CHUNKS_PATH,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    COLLECTION_NAME,
    VECTOR_SIZE,
)

def build_index():
    if not PDF_PATH.exists():
        raise FileNotFoundError(f"PDF not found at {PDF_PATH}")

    print(f"Loading document from: {PDF_PATH}")
    loader = PyPDFLoader(str(PDF_PATH))
    docs = loader.load()
    print(f"Loaded {len(docs)} pages.")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    chunks = text_splitter.split_documents(docs)
    print(f"Created {len(chunks)} text chunks.")

    # Save chunks for BM25 retriever
    DB_DIR.mkdir(parents=True, exist_ok=True)
    with open(CHUNKS_PATH, "wb") as f:
        pickle.dump(chunks, f)

    # Persist Qdrant vector store to disk
    print("Creating embeddings and indexing into persistent Qdrant store...")
    embeddings = FastEmbedEmbeddings()
    client = QdrantClient(path=str(DB_DIR))

    if client.collection_exists(COLLECTION_NAME):
        client.delete_collection(COLLECTION_NAME)

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
    )

    vectorstore = QdrantVectorStore(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding=embeddings,
    )
    vectorstore.add_documents(chunks)
    print(f"Indexing complete! Persisted to {DB_DIR}")

if __name__ == "__main__":
    build_index()