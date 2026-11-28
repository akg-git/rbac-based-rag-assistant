# AGENTS.md: Developer and AI Assistant Instructions

## 8.1 Project Goal
DocuFi is an internal role-aware enterprise assistant combining ChromaDB RAG and DuckDB Text-to-SQL.
It provides natural-language insights over departmental files while strictly enforcing RBAC boundaries.

## 8.2 Documentation Index
- `docs/RULES.md`: Mandatory coding standards, security guardrails, and read-first protocols.
- `docs/TASKS.md`: Active task roadmap, task statuses (`T-001`+), and current engineering focus.
- `docs/PRD.md`: Functional scope, user stories, feature registry (`F-01`+), and acceptance criteria.
- `docs/TRD.md`: System architecture, schemas, API specifications, and key technical decisions.
- `docs/AFD.md`: Screen registry (`S-01`+), user interaction flows, button maps, and sequence diagrams.
- `docs/DESIGN.md`: Design system, role badge colors, mode chips, and UI component standards.
- `docs/MEMORY.md`: Error and fix log (`ERR-001`+), known gotchas, and reusable engineering lessons.
- `README.md`: Resume showcase, system overview, architecture diagram, and local setup guide.

## 8.3 Start-of-Task Checklist
1. Read `docs/RULES.md` for coding constraints and non-negotiable prohibitions.
2. Read `docs/TASKS.md` §5.5 to verify the Current Focus and dependencies.
3. Review relevant domain sections in `docs/PRD.md`, `docs/TRD.md`, and `docs/AFD.md`.
4. Inspect the target source code and existing test cases in `app/*/tests/`.

## 8.4 End-of-Task Checklist
1. Run relevant unit tests to verify zero regressions.
2. Update task status and session log in `docs/TASKS.md`.
3. Record any newly discovered errors, root causes, and fixes in `docs/MEMORY.md`.
4. Refresh the header stamp date and commit hash on modified documentation files.
5. Provide a concise summary of changes and touched files.
