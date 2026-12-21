# Technical Requirements Document (TRD): DocuFi

## 2.1 Architecture Overview

```mermaid
flowchart TD
    subgraph Client["Presentation Tier (Streamlit)"]
        UI["Streamlit Frontend (localhost:8501)"]
    end

    subgraph Server["Application Tier (FastAPI)"]
        API["FastAPI App (localhost:8000)"]
        MW["Audit Context Middleware (X-Request-ID, X-Correlation-ID)"]
        AUTH["HTTP Basic Auth & Argon2 Verification"]
        CACHE["In-Memory Response TTL Cache"]
        QC["Query Classifier (LLM Intent Detection)"]
        SQL_ENG["DuckDB Text-to-SQL Engine with AST Validator"]
        RAG_ENG["RAG Pipeline (ChromaDB + Cohere Rerank)"]
    end

    subgraph Data["Persistence Tier"]
        SQLITE[("SQLite: roles_docs.db")]
        DUCK[("DuckDB: structured_queries.duckdb")]
        CHROMA[("ChromaDB: chroma_db/")]
        JSONL[("Audit Log: audit_events.jsonl")]
    end

    subgraph External["External Cloud AI Providers"]
        GROQ["Groq Cloud API (Llama 3.3 / GPT-OSS-120B)"]
        COHERE["Cohere API (Rerank English v3.0)"]
        HF["HuggingFace Hub (all-MiniLM-L6-v2)"]
    end

    UI -->|HTTP Basic + REST JSON/Multipart| MW
    MW --> API
    API --> AUTH
    AUTH -->|User/Role Lookup| SQLITE
    API --> CACHE
    API --> QC
    QC -->|Classification Prompt| GROQ
    QC -->|Intent: SQL| SQL_ENG
    QC -->|Intent: RAG / Fallback| RAG_ENG
    SQL_ENG -->|SQL Generation Prompt| GROQ
    SQL_ENG -->|Schema Validation & Query| DUCK
    RAG_ENG -->|Dense Vector Query| CHROMA
    RAG_ENG -->|Reranking| COHERE
    RAG_ENG -->|Context Prompt| GROQ
    API -->|Security & Query Audit Events| JSONL
```

## 2.2 Tech Stack Table

| Layer | Choice | One-Line Reason |
|---|---|---|
| Language | Python `>=3.10` | Shared language for API, data processing, LLM orchestration, and evaluation |
| API Framework | FastAPI `0.135.3` | Typed request handling and async-friendly REST endpoints |
| Frontend UI | Streamlit `1.56.0` | Rapid internal data-assistant interface with role-specific views |
| Authentication | HTTP Basic / Passlib / Argon2 | Simple prototype authentication with secure hashed stored passwords |
| Relational DB | SQLite 3 | Lightweight local store for users, roles, documents, and embedding state |
| Analytics DB | DuckDB `1.5.2` | Embedded analytical SQL engine for uploaded CSV tables |
| Vector Store | ChromaDB `1.5.7` | Local semantic retrieval with metadata filters |
| LLM Orchestration | LangChain `1.2.15` / LangGraph `1.1.6` | Prompt chaining and conversational retrieval pipelines |
| LLM Inference | Groq API (`ChatGroq`) | Ultra-fast Llama-3.3 and GPT-OSS-120B inference for low-latency chat |
| Reranker | Cohere `5.21.1` | Cross-encoder precision reranking for retrieved semantic chunks |
| Embeddings | Hugging Face `all-MiniLM-L6-v2` | Efficient 384-dimensional dense vector embeddings |
| Evaluation Framework | Custom Python 7-Domain Framework | Modular benchmarking of answer quality, security, latency, and SQL |

## 2.3 Pinned Versions
Key pinned versions from `requirements.txt`:
- `fastapi==0.135.3`, `uvicorn==0.44.0`, `starlette==1.0.0`
- `streamlit==1.56.0`, `requests==2.33.1`
- `duckdb==1.5.2`, `chromadb==1.5.7`
- `langchain==1.2.15`, `langchain-core==1.2.28`, `langgraph==1.1.6`
- `groq` (via `ChatGroq`), `cohere==5.21.1`, `openai==2.31.0`
- `passlib==1.7.4`, `pydantic==2.13.0`, `pytest==9.0.3`

## 2.4 Folder and Module Structure
```text
rbac-based-rag-assistant/
├── app/                              # Application core package
│   ├── authentication/               # HTTP Basic auth and Argon2 password hashing
│   ├── DocuFi-Frontend/              # Streamlit multi-page interface and CSS styling
│   ├── models/                       # Pydantic request models
│   ├── rag_evaluator/                # 7-domain benchmarking and executive reporting
│   ├── routes/                       # FastAPI APIRouter endpoints
│   ├── schemas/                      # SQLite and DuckDB connection and schema setup
│   ├── services/                     # Service layer package stubs
│   └── utils/                        # Core utilities (RAG, SQL, classification, caching, audit)
├── assets/                           # Global CSS styling files
├── chroma_db/                        # ChromaDB persistent storage (Vector Database)
├── docs/                             # Architecture and project specifications
├── resources/data/                   # Seed departmental raw files (.md, .csv)
└── static/                           # DuckDB persistent storage, images, and upload store
```

## 2.5 Data Model
### SQLite Schema (`roles_docs.db`)
- `users`: 
    `id`: INTEGER PRIMARY KEY AUTOINCREMENT, 
    `username`: TEXT UNIQUE NOT NULL, 
    `password`: VARCHAR(255) NOT NULL, 
    `role`: TEXT NOT NULL
- `roles`: 
    `id`: INTEGER PRIMARY KEY AUTOINCREMENT, 
    `role_name`: TEXT UNIQUE NOT NULL
- `documents`: 
    `id`: INTEGER PRIMARY KEY AUTOINCREMENT, 
    `filename`: TEXT NOT NULL, 
    `filepath`: TEXT NOT NULL,
    `role`: TEXT NOT NULL,
    `headers_str`: TEXT,
    `embedded`: INTEGER DEFAULT 0

### DuckDB Schema (`structured_queries.duckdb`)
* Dynamic analytical tables created from uploaded CSV files (e.g. `hr_data` with columns matching CSV headers).
- `tables_metadata`: 
    `table_name`: TEXT,
    `role`: TEXT

### Vector Store Collection (`chroma_db`)
- Collection: `rag_documents`
- Document Metadata: `{"role": "<role>", "source": "<filename>"}`
- Seed Data Note: Sample files stored under `resources/data/`

## 2.6 API Specification
| Method | Path | Auth | Request Shape | Response Shape | Error Codes |
|---|---|---|---|---|---|
| `POST` | `/chat` | Required (HTTP Basic) | JSON: `{"question": str, "history": list}` | JSON: `{"user": str, "role": str, "mode": str, "sql": str, "answer": str, "sources": list}` | 400, 401, 403, 500 |
| `POST` | `/upload-docs` | Required (C-Level) | Multipart: `file: UploadFile`, `role: str` | JSON: `{"message": str, "filename": str, "role": str, "embedded": int}` | 400, 401, 403, 500 | 
| `POST` | `/admin/embedding/retry` | Required (C-Level) | None | JSON: `{"message": str, "embedded_count": int, "unembedded_count": int}` | 401, 403, 500 |
| `GET` | `/admin/embedding-status` | Required (C-Level) | None | JSON: `{"total": int, "embedded_count": int, "unembedded_count": int, "embedded_docs": list, "unembedded_docs": list}` | 401, 403 |
| `GET` | `/login` | Required (HTTP Basic) | None | JSON: `{"message": str, "username": str, "role": str}` | 401 |
| `GET` | `/roles` | Required (HTTP Basic) | None | JSON: `{"roles": list[str]}` | 401 |
| `GET` | `/user-info/{username}` | Required (HTTP Basic) | Path param: `username: str` | JSON: `{"username": str, "role": str}` | 401, 404 |
| `POST` | `/create-user` | Required (C-Level) | Form: `username: str`, `password: str`, `role: str` | JSON: `{"message": str}` | 400, 401, 403 |
| `POST` | `/delete-user` | Required (C-Level) | Form: `username: str`, `role: str` | JSON: `{"message": str}` | 401, 403, 404, 500 |
| `POST` | `/create-role` | Required (C-Level) | Form: `role_name: str` | JSON: `{"message": str}` | 400, 401, 403 |
| `POST` | `/logout` | Required (HTTP Basic) | None | JSON: `{"message": str, "user": str}` | 401 | 

## 2.7 Authentication & Authorization
- **Credentials Validation:** Handled by `authenticate` dependency extracting credentials via `fastapi.security.HTTPBasicCredentials`
- **Password Hashing:** Argon2 verification via `CryptContext`
- **Session Model:** Stateless HTTP Basic authorization per request; Streamlit caches active credentials in `st.session_state.auth = (username, password)`
- **Role Scoping:**
  - C-Level: Full administrative access, global SQL querying, and unrestricted vector chunk retrieval.
  - Departmental Roles: Access to `<role>` and `general` documents/tables only.
  - General: Access to `general` documents only.

## 2.8 AI Integration
- **Providers & Models:** Groq Cloud API running `openai/gpt-oss-120b` (primary) and `llama3-70b-8192` (fallback).
- **RAG Components:**
  - **Document Loader:** Custom loader (`pandas.read_csv` for `.csv` rows; UTF-8 file read for `.md`/`.txt`) converting files into `Document` objects (`langchain_core.documents.Document`) with `role` and `source` metadata.
  - **Text Splitter & Embeddings:** Chunks documents via `RecursiveCharacterTextSplitter` (`chunk_size=1000`, `chunk_overlap=200`) and encodes 384-dim vectors via `HuggingFaceEmbeddings` (`all-MiniLM-L6-v2`).
  - **Vector Store:** Persists and indexes embeddings locally in `Chroma` (`static/data/chroma_db`).
  - **Retriever:** Role-scoped `Chroma.as_retriever` (`k=10`) with metadata filtering (unfiltered for `c-level`, `general`-only for `general`, and `{"role": {"$in": [role, "general"]}}` for departments).
  - **Reranker:** Conditionally wraps the base retriever in `ContextualCompressionRetriever` with `CohereRerank` (`rerank-english-v3.0`, `top_n=4`) when `COHERE_API_KEY` is set.
  - **Chains:** Builds the end-to-end RAG execution pipeline using `create_retrieval_chain`, `create_stuff_documents_chain`, and `ChatGroq`.
- **Prompts (`ChatPromptTemplate`):** Summarizes few-shot intent classification (`SQL` vs `RAG`), role-scoped DuckDB Text-to-SQL (`SELECT`-only), conversational history reformulation, and grounded RAG answer synthesis.
- **Streaming:** synchronous request-response execution.
- **Retries & Backoff:** Up to 3 self-correction iterations on SQL errors with exponential backoff; tenacity-style exponential retry on RAG chain.
- **Prompt Injection Defense:** AST validation via `sqlparse` rejects multiple statements, CTEs, mutations, and table functions.

## 2.9 External Services

| Service | Purpose | Key Variable Name | Fallback |
|---|---|---|---|
| Groq Cloud API | LLM Inference (RAG & SQL) | `GROQ_API_KEY` | Fallback to secondary model / RAG cascade |
| Cohere API | Semantic Reranking | `COHERE_API_KEY` | Skips reranker, uses raw Chroma rank |
| Hugging Face | Local Embedding Weights | `HF_API_KEY` | Cached local weights |
| LangSmith | LLM Tracing / Observability | `LANGCHAIN_API_KEY` | Tracing disabled if unconfigured |

## 2.10 Environment and Configuration

| Variable Name | Required / Optional | Purpose | Used In |
|---|---|---|---|
| `GROQ_API_KEY` | Required | Authentication key for Groq inference | `app/utils/query_classifier.py`, `app/utils/rag_module.py`, `app/utils/sql_query.py` |
| `GROQ_MODEL` | Optional | Specifies LLM model name (defaults to `openai/gpt-oss-120b`) | `app/utils/rag_module.py`, `app/utils/sql_query.py`, `app/utils/context_memory.py` |
| `COHERE_API_KEY` | Optional | Enables Cohere cross-encoder reranker | `app/utils/rag_chain.py` |
| `LANGCHAIN_API_KEY` | Optional | LangSmith telemetry and trace reporting | `app/utils/rag_module.py` |
| `LANGCHAIN_TRACING_V2` | Required | Enables LangChain v2 tracing | `app/utils/rag_module.py` |
| `LANGCHAIN_ENDPOINT` | Optional | Endpoint URL for LangSmith API | `app/utils/rag_module.py` |
| `LANGCHAIN_PROJECT` | Optional | Project identifier in LangSmith dashboard | `app/utils/rag_module.py` |
| `HF_API_KEY` | Required | Hugging Face model hub token | `.env` |

## 2.11 Deployment and Infrastructure
- **Hosting Plan:** 
  - Current Plan: Streamlit Community Cloud
  - Future Plan: Streamlit Community Cloud + Render | Oracle Cloud VM
- **Build / Run Steps:**
  1. Backend API: `uvicorn app.main:app --host 0.0.0.0 --port 8000`
  2. Frontend UI: `streamlit run app/DocuFi-Frontend/landing_page.py --server.port 8501`
- **CI / Containerization:** `NA [No CI workflows or Dockerfile implemented]`.
- **Rollback Approach:** `prototype repository managed via git checkout`.

## 2.12 Security Baseline
- **Input Validation:** Enforced via Pydantic (`ChatRequest`) and form validators.
- **SQL Injection Prevention:** Enforced via `sqlparse` AST parsing, token blacklisting, and dynamic catalog authorization.
- **Rate Limiting:** `NA [no rate limiting middleware implemented in FastAPI]`.
- **CORS Configuration:** `NA [default FastAPI CORS configuration without explicit CORSMiddleware]`.
- **Secrets Management:** Loaded from `.env` via `python-dotenv`; no raw secrets committed to git.

## 2.13 Testing Strategy
- **Framework:** Pytest 9.0.3 configured via `pyproject.toml` (`addopts = "--import-mode=importlib"`, `testpaths = ["app"]`).
- **Test Inventory (12 files, 83 tests total):**
  - RAG Evaluator: `answer_quality` (8 tests), `audit_monitoring` (7 tests), `latency` (6 tests), `rbac_security` (13 tests), `reports` (5 tests), `retrieval` (10 tests), `text_to_sql` (13 tests), `vector_db` (4 tests).
  - Utils: `audit_context` (4 tests), `audit_events` (2 tests), `response_cache` (5 tests), `sql_query_security` (6 tests).
- **Run Command (listed only):** `pytest`

## 2.14 Key Decisions

| Title | Chose X over Y | Why |
|---|---|---|
| Dual Analytical Engine | DuckDB for CSVs and ChromaDB for Documents | Separates structured analytical SQL execution from unstructured semantic retrieval |
| In-Memory Cache Pattern | TTL-based cache over external Redis | Minimizes infrastructure dependencies for local portfolio deployment |
| Audit Trail Persistence | Append-only JSONL with SHA-256 hashes over RDBMS tables | Enables lightweight, tamper-evident audit logging without database locks |
| AST SQL Validation | Python `sqlparse` AST verification over raw regex | Reliably detects multi-statement queries, CTEs, and table mutations |
| Password Security | Argon2 hashing via Passlib over bcrypt/MD5 | Modern memory-hard hashing resistant to GPU-based attacks |
