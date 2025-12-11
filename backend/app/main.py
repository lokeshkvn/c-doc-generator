"""FastAPI scaffold with upload validation and temp-dir handling."""
import shutil
import tempfile
from pathlib import Path
from typing import List

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .ast_grep import extract_functions
from .llm import generate_docs as generate_llm_docs
from .models import FunctionData, FunctionDoc

app = FastAPI(title="C/C++ Doc Generator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ALLOWED_EXTENSIONS = {".c", ".cpp", ".h", ".hpp"}
MAX_TOTAL_BYTES = 10 * 1024 * 1024  # 10 MB total across all files
CHUNK_SIZE = 1024 * 1024  # 1 MB


def _validate_filename(filename: str) -> None:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {ext}. Allowed: {sorted(ALLOWED_EXTENSIONS)}",
        )


async def _save_uploads_to_temp(files: List[UploadFile]) -> list[Path]:
    """Persist uploads to a temp directory; enforce size limits."""
    temp_dir = Path(tempfile.mkdtemp(prefix="cdocgen-"))
    total_bytes = 0
    saved_paths: list[Path] = []

    try:
        for upload in files:
            _validate_filename(upload.filename)
            dest = temp_dir / Path(upload.filename).name
            with dest.open("wb") as outfile:
                while True:
                    chunk = await upload.read(CHUNK_SIZE)
                    if not chunk:
                        break
                    total_bytes += len(chunk)
                    if total_bytes > MAX_TOTAL_BYTES:
                        raise HTTPException(
                            status_code=400,
                            detail=f"Total upload size exceeds {MAX_TOTAL_BYTES // (1024 * 1024)} MB limit.",
                        )
                    outfile.write(chunk)
            saved_paths.append(dest)
    except Exception:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise

    return saved_paths


@app.post("/generate")
async def generate_docs_endpoint(files: List[UploadFile] = File(...)):
    """Accepts uploaded C/C++ files, validates, saves to temp, and returns generated docs."""
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded.")

    saved_paths: list[Path] = []
    try:
        saved_paths = await _save_uploads_to_temp(files)
        print("Saved_paths", saved_paths)
        matches = extract_functions(saved_paths)
        print("matches", matches)
        functions_data = [FunctionData(**m) for m in matches]

        docs: List[FunctionDoc] = []
        if functions_data:
            docs = await generate_llm_docs(functions_data)
        else:
            docs = [
                FunctionDoc(
                    name="placeholder_function",
                    signature="int placeholder_function(int a, int b)",
                    extracted_comment="Placeholder comment",
                    generated_doc="Documentation will be generated here.",
                )
            ]

        return JSONResponse({"functions": [d.dict() for d in docs]})
    finally:
        if saved_paths:
            shutil.rmtree(saved_paths[0].parent, ignore_errors=True)


@app.get("/health")
async def health_check():
    return {"status": "ok"}

