# AI Behavior and Coding Rules: DocuFi

## 6.1 Read-First Protocol
Before modifying or extending any code, agents and developers must read files in this exact sequence:
1. `docs/RULES.md` file for operational guidelines.
2. `docs/TASKS.md` to identify the active Current Focus.
3. Relevant architectural specifications: `docs/PRD.md` (feature boundaries), `docs/TRD.md` (data models & APIs), and `docs/AFD.md` (user journeys).
4. Target source code files and their corresponding unit tests in `app/*/tests/`.

## 6.2 Scope Rules
- Implement only the explicitly assigned task; do not introduce unrequested refactorings or speculative abstractions.
- Preserve the established folder structure (`app/`, `docs/`, `resources/`, `static/`). Never create, rename, or delete top-level folders.
- If requirements are ambiguous or conflict with existing code, flag the ambiguity explicitly rather than making assumptions.

## 6.3 Code Standards
- **Python Version:** Python `>=3.10` type annotations (`list[str]`, `str | None`, `Optional`)
- **Linter & Type Checker:** Configured for Pyright via `pyproject.toml` (`extraPaths = ["app/DocuFi-Frontend"]`)
- **FastAPI Conventions:** Use `APIRouter`, Pydantic models for request bodies, and dependency injection for authentication (`Depends(get_audit_context)`)
- **Docstrings & Logging:** Include descriptive docstrings on public utility functions; log operational events via `logging.getLogger(__name__)`

## 6.4 Architecture Rules
- Strictly respect tier separation as specified in `TRD.md §2.4`.
- Keep database queries and LLM orchestration out of the frontend (`app/DocuFi-Frontend/`). The frontend must communicate with the backend exclusively via REST API calls.
- Encapsulate database connections: SQLite connections must remain thread-safe (`check_same_thread=False`), and DuckDB connections must be opened and closed per operation to prevent catalog concurrency locks.

## 6.5 UI Rules
- Use only design tokens and styles defined in `docs/DESIGN.md` and `app/DocuFi-Frontend/ui_theme.py`.
- Do not introduce inline arbitrary color HEX codes or unvetted font families in Streamlit components.
- Always display execution provenance (SQL expanders, document reference source tags, and mode chips).

## 6.6 Dependency Rules
- Do not install new packages without explicit owner consent.
- When new dependencies are mandatory, add pinned versions to `requirements.txt` and declare them in `pyproject.toml`.

## 6.7 Security and Error Rules
- Never hardcode API keys, passwords, or secrets in code, configuration, or documentation.
- All user input queries must be sanitized; SQL statements must be validated against `validate_sql_query` AST safety checks before execution.
- Never catch generic exceptions silently; return descriptive HTTP error codes (400 for bad input, 401 for unauthorized credentials, 403 for permission breaches, 404 for missing entities, 500 for unexpected failures).

## 6.8 Git Rules
- Match the conventional commit style [PROPOSED]:
  - `feat:` for new capabilities
  - `fix:` for bug fixes
  - `docs:` for documentation updates
  - `refactor:` for code reorganization without behavior change
  - `test:` for test additions or updates

## 6.9 Change Safety
- Never delete working code without confirmation.
- Present a concrete modification plan before executing multi-file edits or refactoring shared utilities.

## 6.10 Communication Rules
- After completing a task, summarize all file changes, cite affected paths with line numbers, and verify whether all existing tests pass.

## 6.11 Document Maintenance
- Update `docs/TASKS.md` immediately upon completing or adding any task.
- Log every fixed defect or runtime gotcha in `docs/MEMORY.md`.
- Refresh the header stamp (`Verified against commit <hash> on <YYYY-MM-DD>`) on any document modified.

## 6.12 Antigravity Notes
- Antigravity's own internal artifacts (`task.md`, `implementation_plan.md`, `walkthrough.md`) are agent scratchpads and are completely separate from the repository's source of truth (`docs/TASKS.md`).

## 6.13 Never-Do List
1. Never bypass the RBAC filter in `app/utils/rag_module.py` or table authorization in `app/utils/sql_query.py`.
2. Never log or output secret keys (`GROQ_API_KEY`, etc.) or plaintext user passwords in logs or audit files.
3. Never execute destructive DDL/DML statements (`DROP`, `DELETE`, `UPDATE`, `ALTER`) inside the text-to-SQL engine.
4. Never execute backend database queries directly from Streamlit frontend scripts.
