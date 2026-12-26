# Design System and UI/UX Specification: DocuFi

## 3.0 Logo Design

DocuFi logo: glass‑morphic square (256×256 px) and rounded‑rectangle header (400×120 px, 12 px radius). Gradient `linear‑gradient(135deg,#6366f1 0%,#a855f7 100%)`, white Inter 600 uppercase text, optional white data‑lens icon with rgba(255,255,255,0.2) outline, 0 2px 8px shadow, 95 % opacity.

## 3.1 Design Principles and Tone
The visual interface embodies an enterprise analytics aesthetic: modern, dense, transparent, and security-centric. Visual cues emphasize role privilege levels and execution modes.

Principles evidenced:
- Role transparency through persistent color-coded badges.
- Execution provenance via expandable query details.
- Clean containerized layout with subtle glassmorphic backdrop filters.

## 3.2 Color Tokens

| Token Name | Value / HEX | Purpose |
|---|---|---|
| C-Level Role Gradient | `linear-gradient(135deg, #6366f1 0%, #a855f7 100%)` | Executive administrative role badge (`👑`) |
| Finance Role Gradient | `linear-gradient(135deg, #0ea5e9 0%, #2563eb 100%)` | Financial departmental badge (`📊`) |
| HR Role Gradient | `linear-gradient(135deg, #10b981 0%, #059669 100%)` | Human Resources badge (`🧑‍💼`) |
| Engineer Role Gradient | `linear-gradient(135deg, #06b6d4 0%, #0f766e 100%)` | Engineering departmental badge (`⚙️`) |
| Marketing Role Gradient | `linear-gradient(135deg, #ec4899 0%, #db2777 100%)` | Marketing departmental badge (`📢`) |
| General Role Solid/Gradient | `linear-gradient(135deg, #475569 0%, #334155 100%)` (text `#e2e8f0`) | Base organization-wide badge (`👥`) |
| Mode SQL Chip | bg `rgba(59, 130, 246, 0.15)`, text `#60a5fa`, border `#3b82f64d` | Analytical query execution chip |
| Mode RAG Chip | bg `rgba(16, 185, 129, 0.15)`, text `#34d399`, border `#10b9814d` | Semantic retrieval execution chip |
| Mode Fallback Chip | bg `rgba(245, 158, 11, 0.15)`, text `#fbbf24`, border `#f59e0b4d` | Fallback query execution chip |
| Context Memory Tag | bg `rgba(148, 163, 184, 0.1)`, text `#94a3b8`, border `#94a3b840` | Follow-up context tag | [CODE: `app/DocuFi-Frontend/ui_theme.py:96-104`] |
| Timestamp Tag | `#64748b` | Message timestamp label |
| Hero Banner Gradient | `linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(14, 165, 233, 0.05) 100%)` | Welcome banner container |
| Card Container Background | `rgba(255, 255, 255, 0.03)`, border `rgba(255, 255, 255, 0.08)` | Section card container |
| Server Status Dot | `#10b981` | Server connection indicator |

*Light/Dark mode:* Streamlit defaults for light/dark mode container styling with explicit semi-transparent RGBA layers

## 3.3 Typography
- **Primary Body Font:** `'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`
- **Monospace Code Font:** `'JetBrains Mono', monospace !important`
- **Font Sizes:**
  - Headings: `1.15rem` (sidebar title), `1.5rem` / `24px` (page title)
  - Body: `0.95rem` (login subtext), `0.85rem` (standard stream text)
  - Micro-labels: `0.78rem` (role badge), `0.72rem` (mode chip), `0.70rem` (context tag), `0.68rem` (timestamp)
- **Weights:** 300, 400, 500, 600, 700

## 3.4 Spacing and Layout
- **Page Container Width:** `max-width: 1200px !important`
- **Container Padding:** `padding-top: 2rem !important; padding-bottom: 3rem !important`
- **Grid / Columns:** Streamlit dynamic columns: `[1, 1.8, 1]` for login center alignment, `[5, 1.2]` for header action bars, `[1, 2]` for form fields
- **Breakpoints:** `NA [delegated to default Streamlit responsive flexbox layout]`

## 3.5 Style Tokens
- **Border Radius:**
  - Cards & containers: `12px`
  - Chat input widget: `12px`
  - Buttons: `8px`
  - Role pill badges: `20px`
  - Mode chips: `6px`
  - Context tags: `4px`
- **Shadows & Elevation:**
  - Role badge: `box-shadow: 0 2px 8px rgba(99, 102, 241, 0.3)`
  - Button hover: `box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15)` with `transform: translateY(-1px)`
  - Card backdrop blur: `backdrop-filter: blur(10px)`
- **Motion & Transitions:** `transition: all 0.2s ease` on button hover

## 3.6 Component Inventory

| Component | Variants / States | Wired Action |
|---|---|---|
| Role Badge | C-Level, Finance, HR, Engineer, Marketing, General | Profile display |
| Mode Chip | SQL, RAG, Fallback | Visual query classification tag |
| Context Memory Tag | Active (dashed grey outline), Hidden | Displays reformulated query context |
| Chat Message Box | User (`avatar="👤"`), Assistant (`avatar="🤖"`) | Renders message history & metadata |
| Provenance Expanders | SQL Query viewer, Document Sources viewer | Toggles provenance details |
| Quick Question Buttons | Dynamic list based on role | Auto-populates chat input | 
| Ingestion Dropzone | `.csv`, `.md`, `.txt` file uploader | Ingests document for selected role |
| Admin Modals / Forms | Add User, Verify/Delete User, Add Role | Provisioning and access control |

## 3.7 AI UX Patterns
- **Streaming State:** `synchronous request-response execution in backend and Streamlit`
- **Thinking / Processing State:** `st.spinner("Analyzing request, checking RBAC boundaries, and retrieving insights...")`
- **Regenerate / Feedback Buttons:** `NA [no thumbs-up/down or regenerate buttons implemented]`.
- **Copy to Clipboard:** `NA [Native Streamlit code-block copy icons in expanders]`.
- **Error & Fallback Presentation:** Mode chip displays `⚡ Fallback` with amber coloring when SQL translation fails and cascades to RAG

## 3.8 Empty, Loading, and Error States
- **Empty Chat State:** `Hero banner shown with subtitle and quick question recommendations.`
- **Empty Upload / Ingestion:** Warning banner `⚠️ Please select a file before uploading.`
- **Timeout State:** `⏳ Request timed out. The backend server took too long to respond.`
- **Connection Error State:** `❌ Connection failed. Ensure the FastAPI backend is running on http://localhost:8000`.
- **Session Expiry / Logout State:** Success banner `Logged out successfully!` and redirection to `S-01`.

## 3.9 Accessibility Basics
- Visual contrast: White text on colored gradients (`#ffffff` on `#6366f1`, `#0ea5e9`, etc.) ensures high visual readability.
- Semantic HTML tags: Native Streamlit `<h4>`, `<h5>`, `<caption>` elements utilized.
- Explicit ARIA attributes and keyboard-trap testing: `NA [standard Streamlit framework accessibility defaults]`.

## 3.10 Reference Inspiration
`NA [no external design references or third-party Figma designs cited in repository]`
