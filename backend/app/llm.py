"""LangChain/OpenAI doc generation scaffold."""
import asyncio
import os
from typing import Iterable, List

from fastapi import HTTPException
from langchain_openai import ChatOpenAI

from .models import FunctionData, FunctionDoc

DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
LLM_TIMEOUT = float(os.getenv("LLM_TIMEOUT_SECONDS", "20"))
CONCURRENCY = int(os.getenv("LLM_CONCURRENCY", "3"))


def _build_prompt(fn: FunctionData) -> str:
    return (
        "You are a senior C/C++ documentation writer. "
        "Given a function signature and optional existing comments, "
        "produce concise markdown documentation with sections: Summary, Params, Returns, Notes. "
        "If information is missing, state assumptions briefly.\n\n"
        f"Signature:\n{fn.signature}\n\n"
        f"Existing comment:\n{fn.extracted_comment or 'None'}"
    )


async def _generate_one(llm: ChatOpenAI, fn: FunctionData, semaphore: asyncio.Semaphore) -> FunctionDoc:
    async with semaphore:
        try:
            response = await asyncio.wait_for(
                llm.ainvoke(_build_prompt(fn)),
                timeout=LLM_TIMEOUT,
            )
            return FunctionDoc(**fn.dict(), generated_doc=response.content)
        except Exception as exc:  # Broad by design to capture API/network issues.
            return FunctionDoc(**fn.dict(), generated_doc="", error=str(exc))


async def generate_docs(functions: Iterable[FunctionData]) -> List[FunctionDoc]:
    functions_list = list(functions)
    if not functions_list:
        return []

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        # Fail fast with an explicit error.
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY not set")

    llm = ChatOpenAI(model=DEFAULT_MODEL, temperature=0.2, openai_api_key=api_key)
    sem = asyncio.Semaphore(CONCURRENCY)
    tasks = [_generate_one(llm, fn, sem) for fn in functions_list]
    return await asyncio.gather(*tasks)

