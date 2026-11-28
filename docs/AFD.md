# Application Flow Document (AFD): DocuFi

## 4.1 Screen Inventory

| Screen ID | Name | Route / View Condition | Purpose | Access Level | Evidence |
|---|---|---|---|---|---|
| `S-01` | Sign In Screen | `st.session_state.logged_in == False` | User authentication via HTTP Basic | Public / Unauthenticated | [CODE: `app/DocuFi-Frontend/login_handler.py`] |
| `S-02` | Conversational Chatbot View | `st.session_state.logged_in == True` (Chat Tab) | Natural language queries, answers, provenance | All Authenticated Roles | [CODE: `app/DocuFi-Frontend/landing_page.py`] |
| `S-03` | Document Ingestion View | `st.session_state.logged_in == True` (Upload Tab) | Multipart upload and indexing for .csv, .md, .txt | C-Level Only | [CODE: `app/DocuFi-Frontend/landing_page.py`] |
| `S-04` | RBAC Administration View | `st.session_state.logged_in == True` (Admin Tab) | Create users, delete users, and provision roles | C-Level Only | [CODE: `app/DocuFi-Frontend/landing_page.py`] |

## 4.2 Navigation Map
```text
[Browser Navigation: localhost:8501]
    │
    ├── (Unauthenticated) ──> [S-01: Sign In Screen]
    │                              │
    │                              ▼ Valid Credentials (GET /login)
    └── (Authenticated) ────> [Main Workspace (st.session_state.page = "main")]
                                   ├── Tab 1: [S-02: Conversational Chatbot] (All Roles)
                                   ├── Tab 2: [S-03: Document Ingestion] (C-Level Only)
                                   └── Tab 3: [S-04: RBAC Administration] (C-Level Only)
                                   └── Sidebar: Sign Out Button ──> Reset to [S-01]
```

## 4.3 Per-Screen Specification
- **`S-01` (Sign In Screen):**
  - Elements: Welcome header, subtitle, username input, password input (masked), Sign In button, error message banner.
  - Entry points: Application launch or explicit session logout.
- **`S-02` (Conversational Chatbot View):**
  - Elements: Sidebar with user profile card, role badge, session controls (Clear Chat, Export Chat), suggested quick prompts, server connection status indicator, main chat window, avatar icons (`👤` user, `🤖` assistant), mode chips (`SQL`, `RAG`, `Fallback`), collapsible expanders for SQL query and referenced document sources.
  - Entry points: Successful login from `S-01`.
- **`S-03` (Document Ingestion View):**
  - Elements: Refresh form button, role select dropdown, file uploader (`.csv`, `.md`, `.txt`), Ingest & Embed Document button, progress spinner, success/error banners.
  - Entry points: Tab click in main workspace (rendered only for C-level users").
- **`S-04` (RBAC Administration View):**
  - Elements: Refresh dashboard button, Create New User container (username, password, role select, Add User button), Delete User container (username input, Verify User button, permanent delete modal dialog with confirmation/cancel buttons), Create New Role container (role name input, Add New Role button).
  - Entry points: Tab click in main workspace (rendered only for C-level users).

## 4.4 Button and Action Map

| Screen | Element / Action | Result / UI State | Destination | API Called | Failure Behavior |
|---|---|---|---|---|---|
| `S-01` | "Sign In" Button | Validates input; sets session auth | `S-02` Chatbot | `GET /login` | Displays error banner with detail message |
| `S-02` | Query Submit | Submits query, triggers spinner | `S-02` Chatbot | `POST /chat` | Renders inline error message and alert banner |
| `S-02` | Suggested Query Button | Submit frequent/suggested query and triggers execution | `S-02` Chatbot | `POST /chat` | Displays backend error banner |
| `S-02` | "Clear Chat" Button | Resets `st.session_state.messages` | `S-02` Chatbot | None | None |
| `S-02` | "Export" Button | Downloads session JSON file | Local download | None | Disabled if messages list is empty |
| `S-02` | "Sign Out" Button | Clears auth state and cache | `S-01` Login | `GET /logout` (optional) | Resets session state immediately |
| `S-03` | "Ingest & Embed" Button | Ingests file and indexes in vectorstore | `S-03` Ingestion | `POST /upload-docs` | Displays HTTP status code and error details |
| `S-03` | "Refresh Form" Button | Resets upload file state and re-syncs roles | `S-03` Ingestion | `GET /roles` | Displays error alert if roles fail to load |
| `S-04` | "Add User" Button | Provisions new user with role | `S-04` Admin | `POST /create-user` | Displays warning or HTTP error banner |
| `S-04` | "Verify User" Button | Checks username and opens confirmation | `S-04` Admin | `GET /user-info/{username}` | Displays user not found error |
| `S-04` | "Permanently Delete" Button | Deletes user from SQLite | `S-04` Admin | `POST /delete-user` | Displays deletion error banner |
| `S-04` | "Cancel" Button | Dismisses deletion dialog box | `S-04` Admin | None | Clears deletion state |
| `S-04` | "Add New Role" Button | Inserts new authorization role | `S-04` Admin | `POST /create-role` | Displays role exists or creation error |

## 4.5 Core User Journeys
1. **Journey 1: Departmental Query Execution (`F-02`, `F-03`, `F-04` in `S-02`):**
   - User signs in at `S-01` with role credentials (e.g., HR).
   - User types natural language question (e.g., "What is the average salary in engineering?").
   - Backend contextualizes question with history and classifies intent.
   - If SQL, backend generates SQL for `hr_data`, validates AST against allowed tables, executes on DuckDB, and returns answer.
   - User inspects generated SQL via collapsible expander.
2. **Journey 2: Executive Ingestion & RBAC Management (`F-01`, `F-05` in `S-03` & `S-04`):**
   - C-Level user navigates to `S-03` Document Ingestion tab.
   - Selects target role (e.g. `Finance`) and uploads `quarterly_financial_report.md`.
   - Backend registers file in SQLite metadata, chunks text, and embeds into ChromaDB with `role: "finance"`.
   - User switches to `S-04` RBAC tab and provisions a new user assigned to `Finance`.

## 4.6 Auth Flow
```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as Streamlit (S-01)
    participant API as FastAPI (/login)
    participant DB as SQLite (roles_docs.db)

    User->>UI: Enter username & password, click "Sign In"
    UI->>API: GET /login (Authorization: Basic <base64>)
    API->>DB: SELECT password, role FROM users WHERE username = ?
    alt User not found or invalid password
        DB-->>API: No match / Argon2 mismatch
        API-->>UI: HTTP 401 Unauthorized
        UI-->>User: Display error "Invalid username or password"
    else Valid credentials
        DB-->>API: Returns stored hash and role
        API-->>UI: HTTP 200 {"username": u, "role": r}
        UI->>UI: Save to st.session_state (auth, role, logged_in=True)
        UI-->>User: Render Main Workspace (S-02)
    end
```

## 4.7 AI Interaction & Query Routing Flow
```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as Streamlit (S-02)
    participant API as FastAPI (/chat)
    participant QC as Query Classifier (Groq)
    participant SQL as SQL Engine (DuckDB)
    participant RAG as RAG Pipeline (ChromaDB + Groq)

    User->>UI: Submit natural language question
    UI->>API: POST /chat {"question": q, "history": [...]}
    API->>API: Contextualize question with conversational history
    API->>QC: Detect query mode (few-shot prompt)
    QC-->>API: Mode: "SQL" or "RAG"
    alt Mode == "SQL"
        API->>SQL: Translate to SQL & validate AST against role
        alt SQL Execution Success
            SQL-->>API: Result set & synthesized answer
        else SQL Authorization Breach (403)
            SQL-->>API: Raise HTTP 403 Forbidden
        else SQL Error / Empty Results
            API->>RAG: Trigger Automatic Fallback to RAG
            RAG-->>API: Retrieved answer & source chunks
        end
    else Mode == "RAG"
        API->>RAG: Filter ChromaDB chunks by role & synthesize
        RAG-->>API: Retrieved answer & source chunks
    end
    API-->>UI: Response {"user": u, "mode": m, "answer": a, "sources": s, "sql": q}
    UI-->>User: Render assistant message box with provenance expanders
```

## 4.8 Edge Cases and Failure Handling
- **Offline / Server Connection Failure:** Handled in Streamlit with `requests.exceptions.ConnectionError` displaying `❌ Connection failed. Ensure the FastAPI backend is running on http://localhost:8000`.
- **Request Timeout:** Handled with `requests.exceptions.Timeout` displaying `⏳ Request timed out. The backend server took too long to respond.`.
- **Rate Limiting:** Exponential backoff retry loop built into `_invoke_chain_with_backoff` and `_call_groq_with_backoff`.
- **Empty Query Submission:** Frontend validates input before submission; backend enforces `HTTPException(status_code=400, detail="Question cannot be empty")`.
- **Role Permission Denied:** Backend returns HTTP 403; frontend displays warning and suppresses execution.
- **Unembedded Document Ingestion:** Documents uploaded while model is unavailable are flagged with `embedded = 0` in SQLite and can be re-indexed via `POST /admin/embedding/retry`.
