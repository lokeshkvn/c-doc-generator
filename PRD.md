Here’s a PRD (appending to the prior plan) plus a task list.

## PRD: C/C++ Doc Generator (Dockerized, stateless)
- **Goal**: Let users upload C/C++ source files and instantly view AI-generated documentation per function, extracted via ast-grep, generated via LangChain + OpenAI. No DB or persistence.
- **Users**: Developers needing quick docs for unfamiliar C/C++ code.
- **Scope (Must-haves)**:
  - Upload multiple `.c/.cpp/.h/.hpp` files (size limit ~5–10 MB total).
  - Backend extracts functions + nearby doc/comments using ast-grep C/C++ grammars.
  - For each function, send signature + extracted comment (+ limited body context) to OpenAI via LangChain; generate structured doc (summary, params, returns, notes).
  - Streamed responses for instant feel; aggregate and return JSON.
  - Frontend UI to upload, trigger generation, display per-function cards, copy/download results client-side.
  - Stateless: temp storage per request only; clean up after response; no DB or sessions.
- **Nice-to-haves (if time)**:
  - Handle templates/namespaces gracefully; configurable model and temperature.
  - Dark mode, per-function share/copy link, client-side markdown export.
- **Non-goals**:
  - Auth, team sharing, history, persistence, large-repo recursion, IDE plugins.
- **Constraints**:
  - No persistence; temp dirs cleaned post-request.
  - Timeouts on ast-grep and LLM; concurrency limits.
  - Deployment via Docker (frontend + backend) and docker-compose; `OPENAI_API_KEY` env.
- **Success Metrics**:
  - P50 end-to-end under 3–5s for small file sets.
  - ≥90% of functions produce docs without parsing errors on sample set.
  - Zero leftover temp artifacts after requests.
- **UX Notes**:
  - Clear states: ready → uploading → parsing → generating.
  - Show partial/streaming updates; errors as inline toasts.
  - Allow copy per card and “download all” (client-side blob).

