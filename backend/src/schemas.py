from typing import Literal

from pydantic import BaseModel, Field

class TransformRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    mode: Literal["upper", "lower", "reverse"] = "upper"
    strip_whitespace: bool = True

class TransformResponse(BaseModel):
    result: str
    original_length: int   



class SummarizeResponse(BaseModel):
    summary: str
    keywords: list[str]
    language: Literal["zh", "en", "other"]