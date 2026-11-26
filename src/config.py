import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "qdrant_db"
CHUNKS_PATH = DB_DIR / "chunks.pkl"

# Document settings
PDF_PATH = DATA_DIR / "aerospace_deep_space_compendium_200pages.pdf"
CHUNK_SIZE = 600
CHUNK_OVERLAP = 80

# Qdrant & Retrieval settings
COLLECTION_NAME = "aerospace_rag_collection"
VECTOR_SIZE = 384
TOP_K = 3
ENSEMBLE_WEIGHTS = [0.5, 0.5]  # [Dense (Qdrant), Sparse (BM25)]

# NVIDIA LLM settings
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
LLM_MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"
LLM_TEMPERATURE = 0.2
LLM_MAX_TOKENS = 2500