# Product Requirements Document (PRD): DocuFi - Natural Language to Enterprise Insights

## 1.1 App Overview
DocuFi is an internal, role-aware enterprise data assistant designed to answer natural language questions over departmental documents and structured tabular data. It bridges conversational AI and enterprise governance by enforcing role-based access control (RBAC) at both the semantic document retrieval level (ChromaDB) and the analytical structured query level (DuckDB). Provenance is maintained by returning reference sources and generated SQL queries alongside answers.

## 1.2 Goals
- **G-1 Role-Governed Retrieval & Querying:** Prevent unauthorized data access by enforcing strict role boundaries on semantic search and SQL translation.
- **G-2 Dual-Engine Execution with Graceful Fallback:** Intelligently classify user intent to route requests to DuckDB SQL for analytics or ChromaDB RAG for policies, falling back automatically from failed SQL queries to RAG.
- **G-3 Verifiable Evaluation Benchmark:** Provide a comprehensive 7-domain evaluation suite to measure answer quality, retrieval efficacy, RBAC compliance, latency percentiles, and audit integrity.

## 1.3 Target Users & Personas
- **Persona 1: Departmental Employee (e.g. HR / Finance / Engineering)**
  - *Goal:* Rapidly retrieve answers from departmental reports, policies, and spreadsheets without manual searching.
  - *Frustration:* Navigating siloed folders and receiving irrelevant or unverified general responses.

- **Persona 2: Executive / Compliance Administrator (C-Level)**
  - *Goal:* Perform cross-departmental queries, manage user authorizations, ingest corporate documents, and audit system integrity.
  - *Frustration:* Lack of centralized access controls and inability to verify data leakages.

## 1.4 Non-Goals
- Multi-tenant cloud SaaS deployment: `single-organization prototype with local database instances`
- OAuth2/SSO/MFA integration: `authenticated via HTTP Basic credentials and SQLite`
- In-place editing or deletion of indexed document chunks via REST API: `only upload and bulk re-index supported` 
- Distributed task queuing and background workers (e.g., Celery, Redis): `synchronous and thread-pool executor used`

## 1.5 Feature List

| Feature ID | Priority | Description |
|---|---|---|
| `F-01` | P0 | Role-Based HTTP Basic Authentication & User Management (Login, user creation, deletion, role creation, logout, Argon2 hashing) | 
| `F-02` | P0 | Role-Aware Conversational Chat with Intent Classification (Intent detection for SQL vs RAG, context reformulating) | 
| `F-03` | P0 | Natural Language to SQL Analytics (DuckDB SQL generation, AST safety checks, error-feedback retry, SQL-to-RAG fallback) |
| `F-04` | P0 | Filtered Document Retrieval-Augmented Generation (ChromaDB semantic retrieval with role + general boundary filtering, optional reranking) |
| `F-05` | P0 | Secure Tagged Document Ingestion & Embedding (C-Level ingestion of .csv, .md, .txt, metadata tracking, retry unembedded indexing) |
| `F-06` | P0 | Enterprise Audit Monitoring & Security Event Logging (JSONL audit trails, canonical hashing, correlation header tracking) |
| `F-07` | P1 | In-Memory Response Caching (TTL cache with MD5 key hashing, case insensitivity, eviction on document ingestion) |
| `F-08` | P1 | Comprehensive 7-Domain RAG Evaluation Framework (Pipelines for Answer Quality, Retrieval, Security, Latency, Vector DB, SQL, Audit) |
| `F-09` | P0 | Streamlit Enterprise Dashboard & Theme (Multi-tab role-adaptive UI, custom dark styling with CSS tokens, chat export) |
| `F-10` | P2 | Fine-Grained Document Chunk Deletion via UI |
| `F-11` | P1 | OAuth2 / OIDC Single Sign-On Provider Support |

## 1.6 User Stories and Acceptance Criteria (P0 Features)
- **`F-01` Authentication & Role Enforcement:**
  - *Story:* As an authenticated user, I want to log in using my assigned credentials so that my session inherits my department's role privileges.
  - *Given* valid credentials in SQLite `users` table, *When* calling `GET /login`, *Then* return HTTP 200 with `username` and `role`.
  - *Given* invalid credentials, *When* calling `GET /login`, *Then* return HTTP 401 Unauthorized.
  - *Given* a non-C-Level user, *When* attempting `POST /create-user`, *Then* return HTTP 403 Forbidden.
- **`F-02` Intent Classification & Chat:**
  - *Story:* As a user, I want the assistant to understand whether I am asking for numbers or policy text so that it routes to the correct engine.
  - *Given* a question asking about quantitative data, *When* `detect_query_mode` executes, *Then* classify as `SQL`.
  - *Given* a question about qualitative documents, *When* `detect_query_mode` executes, *Then* classify as `RAG`.
- **`F-03` Role-Governed SQL Analytics:**
  - *Story:* As an HR user, I want to query employee records via natural language without risking access to Finance tables.
  - *Given* an HR user query requesting unauthorized table data, *When* `validate_sql_query` executes, *Then* reject the query and return HTTP 403.
  - *Given* a syntax or execution failure in valid SQL, *When* retries fail, *Then* fall back automatically route to RAG.
- **`F-04` Role-Filtered RAG:**
  - *Story:* As a Sales employee, I want semantic search answers restricted to Sales and General policies so that sensitive HR and Executive data remains private.
  - *Given* a Sales user, *When* ChromaDB retrieves chunks, *Then* apply filter `{"$or": [{"role": "sales"}, {"role": "general"}]}` unless user is C-Level.
- **`F-05` Document Ingestion:**
  - *Story:* As a C-Level administrator, I want to upload CSV and Markdown files with target role tags so that they become queryable.
  - *Given* a CSV upload, *When* ingested by C-Level, *Then* register in SQLite, create table in DuckDB, and embed into ChromaDB.
- **`F-06` Audit Monitoring:**
  - *Story:* As a compliance officer, I want every query and authorization check recorded with correlation headers for audit reviews.
  - *Given* any request to `/chat` or admin endpoints, *When* processed, *Then* emit a tamper-evident hashed event into `audit_events.jsonl`.

## 1.7 AI Feature Specification
- **Models:** Groq `openai/gpt-oss-120b` (primary inference for RAG, intent classification, and conversational reformulating); Groq `llama3-70b-8192` (fallback model configured for SQL translation).
- **Embeddings:** HuggingFace `all-MiniLM-L6-v2` (384-dimensional dense vectors).
- **Reranker:** Cohere Rerank API `rerank-english-v3.0`
- **Token Limits & Retries:** Max 3 self-correction retry attempts on SQL generation with backoff. RAG chain incorporates backoff retry for rate limits.
- **Failures & Fallbacks:** SQL parsing/runtime errors automatically fallback to RAG mode; unauthorized table requests trigger HTTP 403.

## 1.8 Non-Functional Basics
- **Response Caching:** In-memory TTL cache with 3600-second expiry to reduce LLM calls for repeated identical questions.
- **Database Thread Safety:** SQLite opened with `check_same_thread=False` and timeout `10.0s`; DuckDB connections opened and closed per operation to prevent locks.
- **Audit Verification:** Request-level tracing via `X-Request-ID` and `X-Correlation-ID` headers.
- **Accessibility:** a11y ARIA attributes or screen-reader audits in Streamlit UI.

## 1.9 Success Metrics
- Demo target metrics: SLA or business KPI targets - TBD
- Evaluator benchmark targets from evaluation reports: Answer quality score >= 0.70, zero security leakage violations in RBAC suite

## 1.10 Product Phases
- **Phase 0:** Core FastAPI endpoints, Streamlit UI, DuckDB SQL translator, ChromaDB vectorstore, Argon2 HTTP Basic auth, audit logger, and 7-domain evaluator.
- **Phase 1:** JWT token-based session handling, document deletion endpoint, dynamic database connection pools.
- **Phase 2:** Multi-tenant enterprise deployment, OIDC SSO, live streaming chat responses.