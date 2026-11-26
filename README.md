# Aerospace & Deep-Space Hybrid RAG

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![LangChain](https://img.shields.io/badge/LangChain-Hybrid%20RAG-green)
![Qdrant](https://img.shields.io/badge/Vector%20DB-Qdrant-red)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-ff4b4b)
![NVIDIA](https://img.shields.io/badge/LLM-NVIDIA%20Nemotron-76b900)

A modular Retrieval-Augmented Generation (RAG) system built for querying technical aerospace and deep-space engineering documentation with verifiable page-level citations. It combines dense semantic search (**Qdrant + FastEmbed**) with sparse lexical search (**BM25**) and a reasoning LLM (**NVIDIA Nemotron**) behind an interactive Streamlit interface.

---

## Key Features

- **Hybrid Retrieval (Dense + Sparse):** Uses an `EnsembleRetriever` (0.5 Qdrant dense vectors + 0.5 BM25 keyword matching) to handle both conceptual questions and exact engineering terminology.
- **Persistent Local Indexing:** Indexes the 200-page PDF once to local disk (`qdrant_db/`) and caches document chunks for BM25, eliminating re-embedding overhead on startup.
- **Grounded, Cited Answers:** Enforces strict context-only generation, preserves physical units, distinguishes stated facts from assumptions, and cites exact PDF page numbers.
- **Interactive Chat UI:** Built with Streamlit, featuring chat history and an expandable source viewer displaying the retrieved PDF pages and raw text snippets.

---

## Architecture

```mermaid
graph LR
    A[200-Page Aerospace PDF] --> B[Recursive Character Chunking<br/>600 chars / 80 overlap]
    B --> C[FastEmbed Embeddings]
    C --> D[(Persistent Qdrant DB)]
    B --> E[(Cached BM25 Chunks)]
    Q[User Query] --> F[Ensemble Hybrid Retriever<br/>0.5 Dense + 0.5 Sparse]
    D --> F
    E --> F
    F --> G[Context + Page Metadata]
    G --> H[NVIDIA Nemotron LLM]
    H --> I[Cited Answer + Source Viewer]
```

### Why Hybrid Search?
Aerospace and astrodynamics documentation is dense with exact terminology (e.g., *Hohmann transfer*, *Hall-effect*, *delta-v*, *specific impulse*). Pure vector search can miss exact technical terms, while pure BM25 misses conceptual relationships. Combining both via Reciprocal Rank Fusion in an Ensemble Retriever improves recall across multi-domain engineering queries.

---

## Tech Stack

| Component | Technology |
| :--- | :--- |
| **LLM** | NVIDIA AI Endpoints (`nvidia/nemotron-3.5-lightning-30b-a3b`) |
| **Embeddings** | FastEmbed (`FastEmbedEmbeddings`, 384-dim) |
| **Vector Store** | Qdrant (Local disk persistence) |
| **Keyword Search** | BM25 (`BM25Retriever`) |
| **Orchestration** | LangChain (`EnsembleRetriever`, LCEL) |
| **Frontend** | Streamlit |

---

## Project Structure

```text
aerospace-hybrid-rag/
├── data/
│   └── aerospace_deep_space_compendium_200pages.pdf
├── scripts/
│   └── 150_page_q_a_pdf_generator.py
├── src/
│   ├── __init__.py
│   ├── config.py        # Paths, chunking, retrieval, and LLM settings
│   ├── ingest.py        # One-time PDF parsing & persistent Qdrant indexing
│   ├── retriever.py     # Hybrid retriever (Qdrant + BM25)
│   └── chain.py         # System prompt, NVIDIA LLM chain, and citation formatter
├── app.py               # Streamlit chat interface with source viewer
├── .env.example         # Environment variable template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Setup & Usage

### 1. Clone the Repository
```bash
git clone [https://github.com/](https://github.com/)<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

### 2. Create a Virtual Environment & Install Dependencies
**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy `.env.example` to `.env` and add your NVIDIA API key:
```env
NVIDIA_API_KEY=your_nvidia_api_key_here
```

### 4. Build the Vector Index (Run Once)
Parse the PDF, generate embeddings, and persist the Qdrant database and BM25 chunks to `qdrant_db/`:
```bash
python -m src.ingest
```

### 5. Launch the Streamlit App
```bash
streamlit run app.py
```

---

## Configuration

All pipeline parameters can be tuned in `src/config.py`:

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `CHUNK_SIZE` | `600` | Maximum characters per document chunk |
| `CHUNK_OVERLAP` | `80` | Character overlap between adjacent chunks |
| `TOP_K` | `3` | Number of chunks retrieved per retriever (Dense & BM25) |
| `ENSEMBLE_WEIGHTS` | `[0.5, 0.5]` | Weighting between Qdrant dense search and BM25 |
| `LLM_MODEL` | `nvidia/nemotron-3.5-lightning-30b-a3b` | NVIDIA endpoint model |
| `LLM_TEMPERATURE` | `0.2` | Low temperature for factual, grounded responses |
| `LLM_MAX_TOKENS` | `2500` | Completion budget (accounts for reasoning tokens) |

---

## Example Query

> **Prompt:** *"Why does switching from a chemical Hohmann transfer to a Hall-effect electric spiral change both the required delta-v and radiation shielding mass, and what systems-level trade-off does this create?"*

The system retrieves the top relevant chunks from both dense and sparse indices, passes them with `[PDF page X]` tags to Nemotron, and outputs a structured engineering breakdown alongside an expandable **View Retrieved Sources** panel showing the exact source passages.

---

## Future Improvements

- Add a **cross-encoder reranker** (e.g., BGE-Reranker or FlashRank) on top of the hybrid retrieval results.
- Support **dynamic PDF uploads** directly from the Streamlit sidebar.
- Add automated RAG evaluation using **RAGAS** (faithfulness, context precision, and answer relevancy).

---

## License

This project is open-source and available under the [MIT License](LICENSE).