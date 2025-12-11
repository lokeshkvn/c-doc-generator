"""Pydantic models for function docs."""
from typing import Optional

from pydantic import BaseModel, Field


class FunctionData(BaseModel):
    name: str
    signature: str
    extracted_comment: str = ""


class FunctionDoc(FunctionData):
    generated_doc: str = ""
    error: Optional[str] = Field(default=None, description="Error if generation failed")

