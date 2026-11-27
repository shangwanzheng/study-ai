import os
from functools import lru_cache

from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()


@lru_cache
def get_client() -> AsyncOpenAI:
    api_key = os.getenv("LLM_API_KEY")
    base_url = os.getenv("LLM_BASE_URL")

    if not api_key:
        raise RuntimeError("LLM_API_KEY is not configured")
    if not base_url:
        raise RuntimeError("LLM_BASE_URL is not configured")

    return AsyncOpenAI(api_key=api_key, base_url=base_url)


def get_model_name() -> str:
    model = os.getenv("LLM_MODEL")
    if not model:
        raise RuntimeError("LLM_MODEL is not configured")
    return model