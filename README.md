<div align="center">

<img src="app/assets/images/docufi_primary_256.png" alt="DocuFi Logo" width="75" height="75" onerror="this.style.display='none'" />

# DocuFi - Natural Language to Enterprise Insights

**Enterprise Role-Aware RAG Assistant to deliver insights across departments**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.135.3-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.56.0-FF4B4B?style=flat&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![DuckDB](https://img.shields.io/badge/DuckDB-1.5.2-FFF000?style=flat&logo=duckdb&logoColor=black)](https://duckdb.org/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-1.5.7-FF6F00?style=flat)](https://www.trychroma.com/)
[![OpenAI](https://img.shields.io/badge/OpenAI-2.31.0-412991?style=flat&logo=openai&logoColor=white)](https://platform.openai.com/)
[![Cohere](https://img.shields.io/badge/Cohere-5.21.1-FF6B35?style=flat&logo=cohere&logoColor=white)](https://cohere.com/)
[![HuggingFace](https://img.shields.io/badge/HuggingFace_Hub-1.10.1-FFD21E?style=flat&logo=huggingface&logoColor=black)](https://huggingface.co/)
[![LangChain](https://img.shields.io/badge/LangChain-1.2.15-1C3C3C?style=flat&logo=langchain&logoColor=white)](https://www.langchain.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.1.6-4A5568?style=flat&logo=langchain&logoColor=white)](https://langchain-ai.github.io/langgraph/)
[![LangSmith](https://img.shields.io/badge/LangSmith-0.7.30-0F172A?style=flat&logo=langchain&logoColor=white)](https://smith.langchain.com/)

</div>

---

## Overview

**DocuFi** is an enterprise-grade conversational AI assistant designed to extract verifiable insights from internal documents and structured departmental records. It combines *ChromaDB vector retrieval* for unstructured documentation (policies, reports, handbooks) with *DuckDB Text-to-SQL analytics* for structured datasets (employee directories, financial figures).

Unlike generic chatbot implementations, DocuFi enforces *Role-Based Access Control (RBAC)* at the database and query-planning layers, guaranteeing that users only retrieve information within their departmental authorization boundaries. Every response includes full data provenance through collapsible SQL queries and document citations.

---

## Live Demo

> 🚀 **Explore the Live Application:** [https://docufi-demo.streamlit.app](https://docufi-demo.streamlit.app)

### Demo Access & Role Credentials

Below is the credential directory for testing multi-department access controls. Each role is restricted to its own domain data plus organization-wide General documents:

<details open>
<summary>🔑 <strong>Click to view / hide Demo Accounts</strong></summary>

#### 👑 C-Level
*Access Scope: Global access across all departmental documents, executive reports and full administrative rights.*
```yaml
admin: admin123
admin2: admin456
lead_engr: lengr
```

#### 👥 General
*Access Scope: Organization-wide public documentation and employee handbook.*
```yaml
user1: user123
user2: user456
user3: user345
```

#### 🧑‍💼 HR (Human Resources)
*Access Scope: Departmental HR structured tables (`hr_data`), internal personnel policies, plus organization-wide General documents.*
```yaml
hr1: hr111
hr2: hr222
hr3: hr333
```

#### ⚙️ Engineer
*Access Scope: Engineering master documentation, technical architecture docs, plus organization-wide General documents.*
```yaml
engr1: eng_1.1
engr2: eng_2.1
```

#### 📊 Finance
*Access Scope: Financial summaries & reports, plus organization-wide General documents.*
```yaml
finemp1: fe.1x
finemp1020: finemp1020
```

#### 📢 Marketing
*Access Scope: Marketing performance documents, plus organization-wide General documents.*
```yaml
markemp_1: memp@1
memp2: memp@2
```

</details>

---

## Screenshots

<table>
  <tr>
    <td width="50%" valign="top">
      <strong><code>S-01</code> Authentication</strong><br />
      <sub>Secure login screen with HTTP Basic authentication and Argon2 verification.</sub><br /><br />
      <img src="./docs/images/login_page.png" alt="S-01 Authentication" width="100%" />
    </td>
    <td width="50%" valign="top">
      <strong><code>S-02</code> Conversational Chat</strong><br />
      <sub>Role-tailored chatbot interface displaying mode chips, SQL expanders, and source citations.</sub><br /><br />
      <img src="./docs/images/chat_tab.png" alt="S-02 Conversational Chat" width="100%" />
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <strong><code>S-03</code> Document Ingestion</strong><br />
      <sub>C-Level multipart upload workflow for <code>.csv</code>, <code>.md</code>, and <code>.txt</code> files with target role tagging.</sub><br /><br />
      <img src="./docs/images/document_upload.png" alt="S-03 Document Ingestion" width="100%" />
    </td>
    <td width="50%" valign="top">
      <strong><code>S-04</code> RBAC Administration</strong><br />
      <sub>User provisioning, credential assignment, role creation, and account deletion dashboard.</sub><br /><br />
      <img src="./docs/images/rbac_administartion_tab.png" alt="S-04 RBAC Administration" width="100%" />
    </td>
  </tr>
</table>

---

## Problem Statement

Modern enterprise knowledge is deeply fragmented across disparate data formats and silos:
1. **Unstructured Knowledge vs. Tabular Silos:** Critical business context is split between qualitative documents (PDFs, Markdown policies) and structured analytics (CSVs, relational databases). Traditional RAG handles text poorly on structured aggregations, while text-to-SQL engines fail on policy text.
2. **Cross-Departmental Confidentiality Breaches:** Traditional enterprise chatbots lack granular data governance, risking accidental leakage of executive financial numbers or employee salary data to unauthorized employees.
3. **Unverifiable Hallucinations:** Generic enterprise search interfaces fail to provide provenance, forcing users to blind-trust generated answers without visibility into underlying SQL or source passages.

**DocuFi solves this** by unifying tabular SQL analytics and vector RAG behind an AST-validated, role-aware gateway that guarantees authorization at the data layer and exposes full execution provenance.

---

## Key Features

- **Dual Query Routing (`F-02`):** Dynamically classifies incoming natural language queries into tabular analytics (`SQL`) or semantic search (`RAG`), with an automatic cascade to RAG if SQL translation fails.
- **Role-Governed Text-to-SQL (`F-03`):** Translates user questions into DuckDB SQL with AST validation, dynamic schema filtering, and 3-iteration self-correcting retry loops.
- **Role-Bounded Semantic Search (`F-04`):** Retrieves relevant chunks from ChromaDB filtered strictly by user role plus shared General documents, enhanced by Cohere cross-encoder reranking.
- **Centralized RBAC Management (`F-01`):** Role hierarchy enforced via SQLite user metadata and Argon2 password hashing, with C-Level administration for roles and accounts.
- **Tamper-Evident Security Audit Trails (`F-06`):** Captures end-to-end request correlation (`X-Request-ID`, `X-Correlation-ID`) and logs JSONL audit records with SHA-256 canonical hashing.
- **Automated 7-Domain Evaluation Suite (`F-08`):** Comprehensive offline and online evaluation framework assessing Answer Quality, Retrieval, RBAC Security, Latency, and SQL fidelity.

---

## Architecture Overview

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

---

## Engineering Highlights
- **AST SQL Injection Defense:** Built custom Python `sqlparse` token validation that rejects table mutations, multiple statements, CTEs, and table-valued functions prior to query execution.
- **Retrieval-Augmented Generation (RAG):** Context-aware dense chunk retrieval from ChromaDB coupled with HuggingFace `all-MiniLM-L6-v2` embeddings and optional Cohere cross-encoder reranking.
- **Hybrid Search Architecture:** Intelligent dual-engine query router directing analytical queries to DuckDB and policy queries to ChromaDB, with zero-friction fallback from SQL to RAG.
- **Department-aware RBAC:** Multi-level authorization enforcing table-level catalog filtering and vector metadata filtering across C-Level, Finance, HR, Marketing, Engineering, and General roles.
- **Metadata Filtering:** Native ChromaDB `$in` query filtering combining authenticated department tags with organization-wide general documents while isolating unauthorized chunks.
- **Multi-tenant Design:** Logical departmental data partitioning across dedicated SQLite catalog metadata, dynamic DuckDB schemas, and isolated vector collections.
- **Secure Document Processing:** Sandboxed multipart ingestion validating file signatures (`.csv`, `.md`, `.txt`), generating AST-safe relational tables, and executing background embedding with retry queues.
- **Zero-Trust Multi-Engine Fallback:** Developed query classifier that detects analytical intent, attempts self-correcting SQL generation with error feedback, and gracefully cascades to ChromaDB RAG on syntax or runtime failures.
- **Tamper-Evident Audit Architecture:** Designed structured JSONL audit tracking with deterministic SHA-256 canonical event hashing and `X-Request-ID` correlation.

---

## Tech Stack

| Layer | Technology | Version | Rationale |
|---|---|---|---|
| **Language** | Python | `>=3.10` | Unified language for API, analytics, LLM pipelines, and benchmarking. |
| **API Framework** | FastAPI | `0.135.3` | High-performance asynchronous REST endpoints with typed Pydantic models. |
| **User Interface** | Streamlit | `1.56.0` | Rapid role-aware data interface with custom CSS design tokens. |
| **Analytics Engine** | DuckDB | `1.5.2` | High-speed analytical engine for CSV datasets without standalone server overhead. |
| **Vector Database** | ChromaDB | `1.5.7` | Embedded vector database with native role metadata filtering. |
| **Orchestration** | LangChain / LangGraph | `1.2.15` / `1.1.6` | Prompt management and conversational retrieval chain orchestration. |
| **LLM Inference** | Groq Cloud API | `openai/gpt-oss-120b` | High-throughput, sub-second latency LLM inference. |
| **Reranker** | Cohere API | `5.21.1` | Precision document chunk reranking for enhanced context precision. |
| **Security & Auth** | Passlib / Argon2 | `1.7.4` | Cryptographic password hashing and verification. |
| **Testing** | Pytest | `9.0.3` | Test runner covering 12 test suites across 83 test cases. |

---

## Project Structure

```text
rbac-based-rag-assistant/
├── app/                              # Core application package
│   ├── authentication/               # HTTP Basic auth and Argon2 hashing
│   ├── DocuFi-Frontend/              # Streamlit multi-page interface and CSS styling
│   ├── models/                       # Pydantic request models
│   ├── rag_evaluator/                # 7-domain benchmarking and executive reporting
│   ├── routes/                       # FastAPI APIRouter endpoints (chat, document, user)
│   ├── schemas/                      # SQLite and DuckDB connection and schema setup
│   └── utils/                        # Query classification, SQL engine, RAG chain, cache, audit
├── assets/                           # Global stylesheets and logo branding
├── docs/                             # Engineering documentation pack
│   ├── images/                       # Application showcase snapshots (image1.png - image4.png)
│   ├── PRD.md                        # Product Requirements Document
│   ├── TRD.md                        # Technical Requirements Document
│   ├── AFD.md                        # Application Flow Document
│   ├── DESIGN.md                     # UI/UX design tokens and component specs
│   ├── TASKS.md                      # Engineering task tracker & roadmap
│   ├── RULES.md                      # AI assistant & developer rules
│   └── MEMORY.md                     # Defect log, gotchas, and working patterns
├── resources/data/                   # Seed departmental raw files (.md, .csv)
├── static/                           # DuckDB persistent storage, images, and upload store
├── AGENTS.md                         # Antigravity developer entry point
├── pyproject.toml                    # Package metadata and tooling config
├── requirements.txt                  # Pinned dependency manifests
└── README.md                         # Project showcase & setup guide
```

---

## Local Setup

### 1. Clone Repository & Setup Virtual Environment
```bash
git clone https://github.com/akg-git/rbac-based-rag-assistant.git
cd rbac-based-rag-assistant
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a `.env` file in the project root (refer to [`docs/TRD.md`](./docs/TRD.md) §2.10):
```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
COHERE_API_KEY=your_cohere_key_optional
LANGCHAIN_API_KEY=your_langsmith_key_optional
```

### 4. Start the FastAPI Backend
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. Start the Streamlit Frontend
In a separate terminal (with virtual environment active):
```bash
streamlit run app/DocuFi-Frontend/landing_page.py --server.port 8501
```
Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Documentation

The project includes a comprehensive documentation pack inside [`docs/`](./docs/):

- 📘 [**PRD.md**](./docs/PRD.md) — Product Requirements Document: user personas, functional goals, and feature registry (`F-01` to `F-11`).
- ⚙️ [**TRD.md**](./docs/TRD.md) — Technical Requirements Document: system architecture, database schemas, and API specifications.
- 🗺️ [**AFD.md**](./docs/AFD.md) — Application Flow Document: screen inventory (`S-01` to `S-04`), button action maps, and sequence flows.
- 🎨 [**DESIGN.md**](./docs/DESIGN.md) — UI/UX Design System: color tokens, role badges, mode chips, and layout spacing.
- 📋 [**TASKS.md**](./docs/TASKS.md) — Task Roadmap & Status Tracker: task roadmap (`T-001` to `T-019`) and active Current Focus.
- 🛡️ [**RULES.md**](./docs/RULES.md) — Coding Standards & Guardrails: architectural rules, security boundaries, and never-do list.
- 🧠 [**MEMORY.md**](./docs/MEMORY.md) — Engineering Knowledge Base: resolved defect log (`ERR-001` to `ERR-004`) and reusable patterns.
- 🤖 [**AGENTS.md**](./AGENTS.md) — Developer & AI Assistant Entry Point: concise workflow checklist and documentation index.

---

## Roadmap

- [x] **`F-01` – `F-09` Core Platform:** Dual query engine, RBAC enforcement, audit logging, and 7-domain evaluation framework.
- [ ] **`F-10` Fine-Grained Document Management:** In-app document and chunk deletion API with automatic ChromaDB vector purge (`T-018`).
- [ ] **`F-11` Enterprise Identity Integration:** OAuth2 / OpenID Connect (OIDC) SSO integration (Okta, Azure AD) (`T-019`).
- [ ] **Asynchronous Task Queue:** Celery/Redis integration for distributed background ingestion of large document repositories.

---

## Known Limitations

- **Authentication Scope:** Uses HTTP Basic authentication suitable for prototype and demonstration setups; production environments require OIDC/SAML integration.
- **Single-Node Execution:** DuckDB and ChromaDB are configured for embedded single-node deployments rather than distributed cloud databases.
- **In-Memory Caching:** Response caching uses a local process TTL cache rather than a distributed cluster cache (e.g., Redis).

---