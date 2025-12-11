"""ast-grep (Python API) integration for extracting functions and nearby comments."""
import os
import re
from pathlib import Path
from typing import List, Optional

from ast_grep_py import SgRoot  # type: ignore
from fastapi import HTTPException

AST_GREP_DEBUG = os.getenv("AST_GREP_DEBUG", "true")

LANG_BY_EXT = {
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".hpp": "cpp",
}


def _lang_for_path(path: Path) -> Optional[str]:
    return LANG_BY_EXT.get(path.suffix.lower())


def _sg_nodes_for_file(path: Path, lang: str):
    """Parse file with ast-grep Python API and return function_definition nodes."""
    try:
        src = path.read_text()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to read {path}") from exc

    try:
        root = SgRoot(src, lang).root()
    except Exception as exc:
        raise HTTPException(status_code=500, detail="ast-grep parse failed") from exc

    nodes = root.find_all(kind="function_definition")

    if AST_GREP_DEBUG:
        print(
            {
                "path": str(path),
                "lang": lang,
                "functions_found": len(nodes),
            }
        )
    return nodes


def _guess_name(signature: str) -> str:
    if not signature:
        return "unknown_function"
    try:
        sig = str(signature)
    except Exception:
        sig = ""
    if not sig:
        return "unknown_function"
    # Take the last plausible identifier before '('.
    try:
        candidates = re.findall(r"([A-Za-z_~][\w:<>]*)\s*\(", sig)
    except re.error:
        return "unknown_function"
    for cand in reversed(candidates):
        if cand not in {"if", "for", "while", "switch", "return", "sizeof"}:
            return cand
    return "unknown_function"


def _extract_signature(lines: List[str], start: int, end: int, text: Optional[str]) -> str:
    if text:
        return text.strip()
    start_idx = max(start - 1, 0)
    end_idx = min(end, len(lines))
    snippet = "".join(lines[start_idx:end_idx]).strip()
    return snippet.split("{", 1)[0].strip() or snippet


def _extract_comment(lines: List[str], start_line: int) -> str:
    """Grab contiguous comment block immediately above start_line."""
    comments: list[str] = []
    idx = start_line - 2  # zero-based line above the function
    in_block = False

    while idx >= 0:
        line = lines[idx].rstrip()
        stripped = line.strip()
        if not stripped:
            if comments:
                break
            idx -= 1
            continue
        if stripped.startswith("//"):
            comments.append(stripped.lstrip("/").strip())
        elif "*/" in stripped or stripped.startswith("*/") or stripped.startswith("*"):
            in_block = True
            comments.append(stripped.lstrip("*/").lstrip("*").strip())
        elif stripped.startswith("/*"):
            comments.append(stripped.lstrip("/*").strip())
            break
        else:
            if in_block:
                comments.append(stripped)
            else:
                break
        idx -= 1
    comments.reverse()
    return "\n".join(c for c in comments if c)


def extract_functions(paths: List[Path]) -> list[dict]:
    """Run ast-grep over provided files and return normalized function info."""
    results: list[dict] = []
    if not paths:
        return results

    for path in paths:
        lang = _lang_for_path(path)
        if not lang:
            continue

        nodes = _sg_nodes_for_file(path, lang)
        if not nodes:
            continue

        try:
            lines = path.read_text().splitlines()
        except Exception:
            lines = []

        for node in nodes:
            rng = node.range()
            start_line = rng.start.line + 1  # convert to 1-based
            end_line = rng.end.line + 1
            text = node.text()
            signature = _extract_signature(lines, start_line, end_line, text)
            name = _guess_name(signature)
            comment = _extract_comment(lines, start_line) if lines else ""
            results.append(
                {
                    "name": name,
                    "signature": signature,
                    "extracted_comment": comment,
                }
            )

    return results

