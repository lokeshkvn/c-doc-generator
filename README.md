## C Doc Generator

Minimal setup and start commands for the scaffolded backend (FastAPI) and frontend (React + Vite + TypeScript).

### Prerequisites
- Python 3.11+
- Node.js 18+ (Node 20 recommended)

### Backend (FastAPI)
1. Create a virtual environment and install deps:
   - `python -m venv .venv`
   - `source .venv/bin/activate`
   - `pip install -r backend/requirements.txt`
2. Start the API (default: http://localhost:8000):
   - `uvicorn backend.app.main:app --reload --port 8000`

### Frontend (Vite React + TS)
1. Install deps (already run once in this repo, but include for completeness):
   - `cd frontend && npm install`
2. Start the dev server (default: http://localhost:5173):
   - `npm run dev`

### Quick smoke test
- Hit the health check: `curl http://localhost:8000/health`
- Open the Vite dev server URL to confirm the React scaffold loads.

### Using /generate with Postman
1. Start the backend (`uvicorn backend.app.main:app --reload --port 8000`) and ensure `OPENAI_API_KEY` is set in your shell if you want real LLM responses.
2. In Postman, create a new request:
   - Method: `POST`
   - URL: `http://localhost:8000/generate`
   - Body: `form-data`
     - Key: `files` (type: File) — attach one or more C/C++ files (`.c`, `.cpp`, `.h`, `.hpp`). You can add multiple `files` entries for multi-file uploads.
3. Send the request. Expected JSON response:
   ```json
   {
     "functions": [
       {
         "name": "placeholder_function",
         "signature": "int placeholder_function(int a, int b)",
         "extracted_comment": "Placeholder comment",
         "generated_doc": "Documentation will be generated here."
       }
     ]
   }
   ```
   When OpenAI is configured, `generated_doc` will contain the model-generated documentation per function, and errors (if any) appear in an `error` field per function.
