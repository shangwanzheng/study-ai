import asyncio
import json
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

from llm import get_client, get_model_name


class SummarizeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)


class SummaryResult(BaseModel):
    summary: str = Field(min_length=1, max_length=500)
    keywords: list[str] = Field(default_factory=list, max_length=5)
    language: Literal["zh", "en", "other"]


async def summarize(text: str) -> SummaryResult:
    if not text.strip():
        raise ValueError("Text must not be empty")

    client = get_client()
    model = get_model_name()

    messages = [
        {
            "role": "system",
            "content": (
                "你是文本分析器。只输出一个JSON对象，不要输出Markdown。"
                "字段为summary、keywords、language。"
                "keywords最多5项，language只能是zh、en或other。"
            ),
        },
        {"role": "user", "content": text},
    ]

    response = await client.chat.completions.create(model=model, messages=messages, temperature=0.2, max_tokens=10000)

    content = response.choices[0].message.content
    if not content:
        raise ValueError("No content received from LLM")

    try:
        raw_data = json.loads(content)
        return SummaryResult.model_validate(raw_data)
    except  (json.JSONDecodeError, ValidationError) as exc:
        raise RuntimeError("model returned an invalid structured result") from exc



if __name__ == "__main__":
    result = asyncio.run(
        summarize("请总结这段文字：流式响应能改善用户等待模型生成内容时的体验。")
    )
    print(result.model_dump_json(indent=2))