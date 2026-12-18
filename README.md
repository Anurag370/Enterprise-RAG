# Enterprise-RAG

An enterprise-oriented Retrieval-Augmented Generation (RAG) foundation for ingesting documents, creating embeddings, storing them in ChromaDB, and retrieving relevant text for a user query.

> **Project status:** This repository currently contains the document-ingestion and retrieval building blocks. A complete chat interface / end-to-end answer-generation flow is not yet exposed by the current `app/main.py` (its `main()` function is empty). The setup below lets you install the project, index your documents, and use the retrieval components from Python.

## Features implemented

- Load **PDF**, **TXT**, and **DOCX** documents.
- Split documents into overlapping text chunks while retaining metadata.
- Generate local text embeddings with Sentence Transformers (`all-MiniLM-L6-v2`).
- Persist document chunks and embeddings in **ChromaDB**.
- Retrieve the top matching chunks for a query.
- Rewrite queries with a Groq-hosted chat model through the `QueryRewriter` component.

## Technology

- Python 3.12+
- LangChain
- Sentence Transformers
- ChromaDB
- Groq / LangChain-Groq
- FastAPI and Streamlit are listed as dependencies, but a runnable API or Streamlit interface is not currently implemented in the provided application entry point.

## Requirements

- Python **3.12 or newer**
- Git
- Internet access for installing Python packages and downloading the embedding model the first time it runs
- A Groq API key only if you want to use the query-rewriting component

## Run it on your device

### 1. Get the project

Clone the repository and enter its folder:

```bash
git clone <YOUR_REPOSITORY_URL>
cd enterprise-rag
```

Replace `<YOUR_REPOSITORY_URL>` with the repository's actual Git URL.

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

If your system uses `python` for Python 3.12, you can substitute `python` for `python3.12`.

### 3. Install dependencies

From the project root, run:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Alternatively, if you use `uv`:

```bash
uv sync
```

### 4. Configure environment variables

Create a file named `.env` in the project root. Add your Groq key if you intend to use query rewriting:

```env
GROQ_API_KEY=your_groq_api_key
LLM_MODEL=qwen/qwen3-32b
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
CHROMA_PERSIST_DIR=./chroma_db
RETRIEVAL_TOP_K=5
RERANK_TOP_K=3
```

Do not commit `.env` or share your API key. The embedding component currently selects `all-MiniLM-L6-v2` directly in code; `EMBEDDING_MODEL` is read in settings but is not currently used to select that model.

### 5. Add documents

Create the input folder if it does not already exist:

```bash
mkdir -p data/documents
```

On Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force data\documents
```

Copy your `.pdf`, `.txt`, and `.docx` files into `data/documents/`.

### 6. Index your documents

There is currently no dedicated ingestion command-line script, so run the pipeline from the project root:

```bash
python -c "from ingestion.pipeline import IngestionPipeline; print(IngestionPipeline().run())"
```

The pipeline loads files from `data/documents`, splits them into chunks, generates embeddings, and stores the chunks in the persistent ChromaDB collection. The first run may take longer because the Sentence Transformers model must be downloaded.

The default ChromaDB persistence directory used by the current vector-store implementation is `data/vector_store`.

### 7. Retrieve relevant chunks from Python

After indexing, you can test retrieval with:

```bash
python -c "from agents.retriever import rag_retriever; print(rag_retriever.retrieve('What does the document say about the company policy?', top_k=5))"
```

Replace the example question with a question relevant to your documents. The retriever returns matching text chunks, metadata, similarity scores, distances, and ranks.

## How the pipeline works

1. **Load:** `ingestion/loader.py` reads PDF, TXT, and DOCX files.
2. **Split:** `ingestion/splitter.py` divides document text into chunks. The default chunk size is 1,000 characters with 200 characters of overlap.
3. **Embed:** `vectorstore/embeddings.py` creates embeddings using `all-MiniLM-L6-v2`.
4. **Store:** `vectorstore/chroma_store.py` saves chunks, metadata, and embeddings in ChromaDB.
5. **Retrieve:** `agents/retriever.py` embeds a query and searches the ChromaDB collection for relevant chunks.
6. **Rewrite (optional component):** `agents/query_rewriter.py` uses the configured Groq model to expand a query for document retrieval.

## Project structure

```text
enterprise-rag/
├── agents/
│   ├── query_rewriter.py
│   └── retriever.py
├── app/
│   ├── config.py
│   └── main.py
├── ingestion/
│   ├── loader.py
│   ├── pipeline.py
│   └── splitter.py
├── vectorstore/
│   ├── chroma_store.py
│   └── embeddings.py
├── data/
│   ├── documents/       # Put source documents here
│   └── vector_store/    # Persistent ChromaDB data
├── .env                 # Create locally; do not commit
├── pyproject.toml
└── requirements.txt
```

## Configuration

The following settings are read by `app/config.py`:

| Variable | Default | Purpose |
|---|---:|---|
| `GROQ_API_KEY` | Empty | API key for the Groq query-rewriting model |
| `LLM_MODEL` | `qwen/qwen3-32b` | Groq chat model used by the query rewriter |
| `CHUNK_SIZE` | `1000` | Text chunk size |
| `CHUNK_OVERLAP` | `200` | Overlap between chunks |
| `CHROMA_PERSIST_DIR` | `./chroma_db` | Configured persistence setting |
| `RETRIEVAL_TOP_K` | `5` | Configured retrieval count |
| `RERANK_TOP_K` | `3` | Configured reranking count |
| `EMBEDDING_MODEL` | Empty | Present in settings; current embedding code uses `all-MiniLM-L6-v2` directly |

**Implementation note:** the current `ChromaStore` constructor uses `data/vector_store` as its persistence directory. The `CHROMA_PERSIST_DIR` setting is defined in configuration but is not wired into that constructor in the provided code.

## Current limitations / next steps

- `app/main.py` is a placeholder; there is no ready-to-launch web app or API in the current entry point.
- The repository includes a retriever and query rewriter, but the complete flow that combines retrieved context with an LLM to generate a grounded final answer is not yet present in the supplied code.
- No authentication, multi-user access control, or tenant-level data isolation is implemented in the supplied code.
- If you plan to expose this to users, add an application/API layer, answer-generation chain, validation, access controls, and tests before deployment.

## Troubleshooting

- **`GROQ_API_KEY` error:** check that `.env` is in the project root and contains a valid key. This key is needed for query rewriting, not for the basic local document-ingestion step.
- **Embedding model download fails:** check your internet connection and try running the command again.
- **No documents found:** confirm that supported files are directly inside `data/documents/` and use `.pdf`, `.txt`, or `.docx` extensions.
- **Import errors:** activate the virtual environment and install dependencies from the project root.
- **No results returned:** make sure indexing completed successfully and that the query relates to content in the indexed documents.

