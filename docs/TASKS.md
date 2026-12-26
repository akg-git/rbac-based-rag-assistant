# Task Tracker and Implementation Plan: DocuFi
Verified against commit 86e3655 on 2026-12-26

## 5.1 Build Strategy
Development follows a modular vertical-slice architecture where each tier (Authentication, Data Storage, AI Orchestration, Evaluation, and Presentation) delivers verified capability before integration.

## 5.2 Project Phases
- **Phase 0: Setup & Infrastructure** — Environment configuration, schema definitions, and package manifests.
- **Phase 1: Authentication & RBAC** — SQLite user storage, password hashing, and role verification.
- **Phase 2: Core Data Stores** — DuckDB catalog initialization, ChromaDB collection setup, and document metadata indexing.
- **Phase 3: Main Features & Handlers** — Text-to-SQL translator, AST validation, and RAG retrieval pipelines.
- **Phase 4: AI Integration & Memory** — Groq model integration, intent classification, and conversation context reformulating.
- **Phase 5: Polish & UI** — Streamlit multi-tab interface, custom enterprise dark CSS styling, and export features.
- **Phase 6: Testing & Evaluation** — 7-domain benchmarking suite, report generator, and unit tests.
- **Phase 7: Deploy and Demo Prep** — Seed dataset loading, demo scenarios, and documentation pack.

## 5.3 Task List

| Task ID | Title | Linked IDs | Dependencies | Done When |
|---|---|---|---|---|
| `T-001` | Project setup, dependencies & SQLite setup | `F-01` | None | SQLite database initializes with `users`, `roles`, and `documents` tables [REF: `app/schemas/sqlitedb.py:17-38`] |
| `T-002` | HTTP Basic Auth & Argon2 password hashing | `F-01`, `S-01` | `T-001` | `authenticate` dependency verifies Argon2 hashes and returns user role [REF: `app/authentication/auth.py:8-36`] |
| `T-003` | User and role management endpoints | `F-01`, `S-04` | `T-002` | `POST /create-user`, `POST /delete-user`, `POST /create-role` enforce C-Level access [REF: `app/routes/user_routes.py:79-251`] |
| `T-004` | DuckDB analytics database & catalog setup | `F-03` | `T-001` | `tables_metadata` table created and connection management lifecycle handles reads/writes safely [REF: `app/schemas/duckdb.py:18-65`] |
| `T-005` | ChromaDB vector store & embeddings | `F-04` | `T-001` | Local ChromaDB vectorstore persists under `chroma_db/` with HuggingFace embeddings [REF: `app/utils/rag_module.py:35-48`] |
| `T-006` | Document upload & indexing router | `F-05`, `S-03` | `T-004`, `T-005` | `POST /upload-docs` registers files, loads CSVs into DuckDB, and embeds into ChromaDB [REF: `app/routes/document_routes.py:82-330`] |
| `T-007` | Unembedded documents status & retry API | `F-05` | `T-006` | `GET /admin/embedding-status` and `POST /admin/embedding/retry` query and update unembedded documents [REF: `app/routes/document_routes.py:342-420`] |
| `T-008` | Intent classifier for query routing | `F-02` | `T-001` | `detect_query_mode` reliably classifies natural language questions into `SQL` or `RAG` [REF: `app/utils/query_classifier.py:8-40`] |
| `T-009` | Text-to-SQL engine with AST validation | `F-03`, `S-02` | `T-004`, `T-008` | `translate_nl_to_sql` generates DuckDB SQL with 3 retries and validates AST against role tables [REF: `app/utils/sql_query.py:29-385`] |
| `T-010` | Role-filtered RAG chain with Cohere reranker | `F-04`, `S-02` | `T-005` | `get_rag_chain` filters retrieval by user role + general, applying optional reranker [REF: `app/utils/rag_module.py:247-282`] |
| `T-011` | Contextual memory question reformulation | `F-02`, `S-02` | `T-008` | `contextualize_question_with_history` reformulates follow-up queries using chat history [REF: `app/utils/context_memory.py:34-89`] |
| `T-012` | In-memory TTL query response caching | `F-07` | `T-001` | `TTLCache` caches responses with 3600s TTL and clears on new document upload [REF: `app/utils/response_cache.py:18-106`] |
| `T-013` | Enterprise audit logging with SHA-256 hashes | `F-06` | `T-001` | `write_audit_event` appends structured events with canonical hashes and correlation IDs [REF: `app/utils/audit_events.py:42-162`] |
| `T-014` | Streamlit multi-tab UI with custom theme | `F-09`, `S-01`-`S-04` | `T-002`, `T-003`, `T-006`, `T-009` | Streamlit frontend provides role-tailored views with custom CSS tokens [REF: `app/DocuFi-Frontend/landing_page.py:10-620`] |
| `T-015` | 7-Domain RAG evaluation framework | `F-08` | `T-009`, `T-010`, `T-013` | Orchestrator and runners execute benchmarks across Answer Quality, Retrieval, Security, Latency, etc. [REF: `app/rag_evaluator/evaluation_pipelines.py:114-342`] |
| `T-016` | Executive Markdown & JSON report generation | `F-08` | `T-015` | `EvaluationReport` calculates composite indices and writes executive summaries to `reports/final_reports/` [REF: `app/rag_evaluator/reports/evaluation_report.py:21-240`] |
| `T-017` | Comprehensive unit test suite | `F-08` | `T-015` | 12 test files covering all evaluators, security, and utils with 83 passing tests [REF: `app/*/tests/`] |
| `T-018` | Document chunk deletion endpoint & UI | `F-10` | `T-006` | C-Level user can delete uploaded files and purge associated ChromaDB vectors [INFERRED: feature not yet implemented] |
| `T-019` | OAuth2 / OIDC authentication integration | `F-11` | `T-002` | Support corporate SSO providers with JWT token verification [INFERRED: feature not yet implemented] |

## 5.4 Status Tracker

| Task ID | Title | Status | Evidence |
|---|---|---|---|
| `T-001` | Project setup & SQLite schema | Done | [REF: `app/schemas/sqlitedb.py:10-38`] |
| `T-002` | HTTP Basic Auth & Argon2 hashing | Done | [REF: `app/authentication/auth.py:8-36`] |
| `T-003` | User and role management endpoints | Done | [REF: `app/routes/user_routes.py:79-251`] |
| `T-004` | DuckDB database & catalog setup | Done | [REF: `app/schemas/duckdb.py:18-65`] |
| `T-005` | ChromaDB vector store & embeddings | Done | [REF: `app/utils/rag_module.py:35-48`] |
| `T-006` | Document upload & indexing router | Done | [REF: `app/routes/document_routes.py:82-330`] |
| `T-007` | Unembedded documents retry API | Done | [REF: `app/routes/document_routes.py:342-420`] |
| `T-008` | Intent classifier for query routing | Done | [REF: `app/utils/query_classifier.py:8-40`] |
| `T-009` | Text-to-SQL engine with AST validation | Done | [REF: `app/utils/sql_query.py:29-385`] |
| `T-010` | Role-filtered RAG chain & reranker | Done | [REF: `app/utils/rag_module.py:247-282`] |
| `T-011` | Contextual memory reformulation | Done | [REF: `app/utils/context_memory.py:34-89`] |
| `T-012` | In-memory TTL query cache | Done | [REF: `app/utils/response_cache.py:18-106`] |
| `T-013` | Enterprise audit logging with hashes | Done | [REF: `app/utils/audit_events.py:42-162`] |
| `T-014` | Streamlit multi-tab UI & theme | Done | [REF: `app/DocuFi-Frontend/landing_page.py:10-620`] |
| `T-015` | 7-Domain RAG evaluation framework | Done | [REF: `app/rag_evaluator/evaluation_pipelines.py:114-342`] |
| `T-016` | Executive evaluation report generator | Done | [REF: `app/rag_evaluator/reports/evaluation_report.py:21-240`] |
| `T-017` | Unit test suite (83 tests) | Done | [REF: `app/*/tests/`] |
| `T-018` | Document chunk deletion endpoint & UI | Todo | [Feature not yet implemented ] |
| `T-019` | OAuth2 / OIDC authentication integration | Todo | [ Feature not yet implemented ] |

## 5.5 Current Focus
**Target:** Implement fine-grained document chunk deletion endpoint and UI (`T-018` / `F-10`).  
**Justification:** Following the resolution of `T-006` (role shadowing during upload), documents can be ingested and role-tagged accurately. However, there is currently no REST endpoint or UI action to delete uploaded documents and purge their associated ChromaDB vector embeddings [REF: `docs/TASKS.md §5.3`].

## 5.6 Definition of Done
A task is marked Done when:
1. Implementation matches the specification in `docs/PRD.md` and `docs/TRD.md`.
2. Code strictly adheres to conventions in `docs/RULES.md`.
3. Associated unit tests exist in `app/*/tests/` without regressions.
4. Relevant documentation in `docs/TASKS.md` and `docs/MEMORY.md` is updated.

## 5.7 Session Log
- **2026-11-23:** Documentation pack generated across `AGENTS.md`, `README.md`, `PRD.md`, `DESIGN.md`, `TRD.md`, `AFD.md`, `RULES.md`, `TASKS.md`, and `MEMORY.md`. Verified against commit `c88ef6b`.
- **2026-11-26:** Resolved `T-006` bug in `app/routes/document_routes.py:82-120`; decoupled caller `audit.role` from target `Form(...)` role parameter and added case-insensitive role normalization against SQLite catalog.
- **2026-12-26:** Enforced 200 KB (`MAX_UPLOAD_SIZE_BYTES = 200 * 1024`) upload limit on both `app/DocuFi-Frontend/landing_page.py` (pre-upload warning + disabled submit) and `app/routes/document_routes.py` (HTTP 413 with bounded read), with unit tests in `app/routes/tests/test_document_routes.py`.
