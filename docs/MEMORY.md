# Memory and Engineering Knowledge Base: DocuFi
Verified against commit c88ef6b on 2026-11-26

## 7.1 Project Snapshot
DocuFi is an internal enterprise conversational assistant delivering role-specific answers across departmental documents (ChromaDB RAG) and structured tabular data (DuckDB Text-to-SQL). It enforces strict role-based access control, maintains provenance with SQL and document source expanders, logs tamper-evident audit events via SHA-256 canonical hashing, and includes a full 7-domain evaluation benchmark suite.

## 7.2 Error and Fix Log

| Error ID | Date | Symptom | Root Cause | Fix | Affected Files | How to Prevent | Evidence |
|---|---|---|---|---|---|---|---|
| `ERR-001` | 2026-10-12 | SQL parsing failures on case-insensitive table/column queries | DuckDB catalog identifiers compared without casefold normalization | Normalized column and table names with `.casefold()` during catalog AST check | `app/utils/sql_query.py` | Always normalize database catalog identifiers prior to AST validation | [CODE: `app/utils/sql_query.py:240-275`, git commit `8b1e47f`] |
| `ERR-002` | 2026-10-05 | Stale RAG and SQL responses served after new document upload | In-memory response cache retained cached answers from prior document state | Injected `rag_response_cache.clear()` and `sql_response_cache.clear()` into document ingestion and retry pipelines | `app/routes/document_routes.py` | Add cache invalidation hooks to all data mutation pathways | [CODE: `app/routes/document_routes.py:73-74`, git commit `44b9b12`] |
| `ERR-003` | 2026-09-29 | Model inference 404/deprecation errors from Groq API | Older Groq model ID decommissioned upstream | Updated model default to `openai/gpt-oss-120b` with env variable override `GROQ_MODEL` | `app/utils/rag_module.py`, `app/utils/context_memory.py` | Parameterize all external model identifiers via environment variables | [CODE: `app/utils/rag_module.py:235`, git commit `f97f5ca`] |
| `ERR-004` | 2026-06-25 | Login authentication failed on valid stored passwords | Argon2 verification exception when handling raw legacy strings | Wrapped password verification in `CryptContext` with automatic deprecation handling | `app/authentication/auth.py`, `app/authentication/hashing.py` | Use unified cryptography context helpers across auth endpoints | [CODE: `app/authentication/hashing.py:3-12`, git commit `20b0289`] |
| `ERR-005` | 2026-11-26 | Target departmental role overwritten with C-Level upon document upload | Route parameter `role: str = Form(...)` was immediately shadowed by `role = audit.role` | Decoupled caller role as `caller_role = audit.role` and normalized target `role` against SQLite `roles` table with `COLLATE NOCASE` | `app/routes/document_routes.py` | Avoid reassigning request parameter variables with caller/session identity variables | [CODE: `app/routes/document_routes.py:82-120`] |

## 7.3 Known Gotchas
- **Target Role Normalization:** When uploading documents, roles must match active catalog entries in SQLite. Case-insensitive lookup with `COLLATE NOCASE` is used to normalize names against canonical database records (resolved in `ERR-005`).
- **DuckDB Catalog File Locks:** DuckDB persistent files cannot be simultaneously accessed by multiple writing processes. Connections must be closed immediately after each operation rather than kept globally open [CODE: `app/schemas/duckdb.py:20-43`].
- **ChromaDB Windows Pathing:** ChromaDB sqlite backing on Windows requires normalized path strings to avoid directory resolution errors [CODE: `app/utils/rag_module.py:42-48`].

## 7.4 Failed Approaches
`NA [chat history not accessible; previous exploratory approaches not recorded in git log]`

## 7.5 Working Patterns
- **AST SQL Security Guard:** Use `sqlparse` token analysis to reject multi-statement queries, table mutations, table-valued functions, and CTEs prior to execution.
- **Dual Engine with Fallback:** Run query classification on reformulated natural language; if SQL translation encounters runtime or syntax errors, fall back seamlessly to ChromaDB RAG.
- **Tamper-Evident Audit Trails:** Generate deterministic SHA-256 hashes of canonical event fields before appending to JSONL.

## 7.6 Useful Commands (Listed Only)
- Run unit test suite: `pytest`
- Start FastAPI backend: `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- Start Streamlit frontend: `streamlit run app/DocuFi-Frontend/landing_page.py --server.port 8501`
- Run evaluation pipeline: `python -m app.rag_evaluator.evaluation_pipelines`

## 7.7 Reusable Lessons
1. Always enforce role-based access at the database query level (catalog metadata and vector filters) rather than trusting client-side presentation controls.
2. Self-correcting retry loops that feed back database error messages into LLM prompts dramatically increase text-to-SQL generation accuracy.
3. Decoupling test runner execution from raw metric computation allows running evaluation suites offline with pre-recorded datasets.
