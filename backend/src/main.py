from fastapi import FastAPI
from src.schemas import TransformRequest, TransformResponse
from src.structured_demo import summarize
app = FastAPI(title="Week 1 AI Chat API")

@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

@app.post("/api/transform", response_model=TransformResponse)
def transform_text(payload: TransformRequest) -> TransformResponse:
    operations = {
        "upper": str.upper,
        "lower": str.lower,
        "reverse": lambda value: value[::-1],
    }

    result = operations[payload.mode](payload.text)
    if payload.strip_whitespace:
        result = result.strip()
    return TransformResponse(result=result, original_length=len(payload.text))

@app.post('/api/summarize')
async def summarize_text(payload: SummarizeRequest) -> SummarizeResponse:
    result = await summarize(payload.text)
    return SummarizeResponse(summary=result.summary, keywords=result.keywords, language=result.language)