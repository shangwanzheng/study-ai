# 第一周自学教材：Python、FastAPI 与 LLM 流式对话应用

> 适合对象：有 JavaScript/TypeScript 和前端工程经验，希望转向 AI 应用开发的工程师。
>
> 学习周期：7 天，每天至少 4 小时。
>
> 本周目标：不追求训练模型，而是独立开发、测试并部署一个支持多轮上下文和 SSE 流式输出的 AI 对话应用。

---

## 一、如何使用这本教材

### 1. 每天的固定节奏

- 45 分钟：阅读概念和官方文档。
- 150 分钟：编码，先理解再独立重写。
- 30 分钟：测试正常输入、边界输入和异常场景。
- 15 分钟：记录收获、报错和尚未理解的问题。

### 2. 学习规则

1. 不要只看代码。关掉教材后，至少独立重写当天核心功能一次。
2. 不要等全部学完再做项目。每天的代码都属于同一个最终项目。
3. 遇到报错，先读完整错误栈，定位第一个与自己代码相关的位置。
4. 调用真实模型会产生费用。设置消费上限，先用短文本测试。
5. API Key 只能放在后端环境变量中，不能提交到 Git，也不能放到前端代码中。
6. 教材中的模型调用使用 OpenAI 兼容接口作为示例。不同服务商的参数可能不同，以你所选服务商的官方文档为准。

### 3. 本周最终作品

项目名称：`week1-ai-chat`。

必须实现：

- Python/FastAPI 后端。
- 大模型非流式调用与结构化输出。
- POST 接口触发 SSE 流式响应。
- 前端逐字渲染、停止生成和失败提示。
- 多轮对话历史与历史长度控制。
- 后端超时、异常处理和基础日志。
- 不依赖真实模型 API 的自动化测试。
- README、环境变量示例、架构图和可运行部署方式。

### 4. 七天路线

| 天数 | 核心主题 | 当日输出 |
|---|---|---|
| Day 1 | Python 工程基础 | 带类型、异常处理和测试的命令行工具 |
| Day 2 | FastAPI 与数据校验 | 可测试的 REST API |
| Day 3 | LLM API 与结构化输出 | 文本摘要与关键词提取程序 |
| Day 4 | SSE 与前端流式渲染 | 可停止的流式 AI 对话 |
| Day 5 | 上下文与稳定性 | 多轮对话、超时、重试和日志 |
| Day 6 | 测试、重构与文档 | 自动化测试和完整 README |
| Day 7 | 部署、演示与复盘 | 在线或可复现运行的最终作品 |

---

## 二、开始前准备

### 1. 环境要求

- Python 3.11 或更高版本。
- 你已熟悉的 Node.js、React/Vue 和 TypeScript 环境。
- Git。
- 一个可用的大模型 API 账号及密钥。
- 推荐使用 VS Code 或你熟悉的编辑器。

### 2. 推荐项目结构

```text
week1-ai-chat/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── schemas.py
│   │   └── llm.py
│   ├── tests/
│   │   └── test_api.py
│   ├── .env.example
│   ├── .gitignore
│   ├── requirements.txt
│   └── Dockerfile
└── frontend/
    └── src/
```

暂时不要引入数据库、Redis、LangChain、向量数据库或复杂状态管理。本周重点是把模型调用的完整链路弄清楚。

### 3. 初始化后端

在 `backend` 目录执行：

```bash
py -m venv .venv
```

激活虚拟环境：

```bash
# Git Bash
source .venv/Scripts/activate

# Windows PowerShell
# .venv\Scripts\Activate.ps1
```

安装依赖：

```bash
python -m pip install --upgrade pip
pip install fastapi "uvicorn[standard]" openai python-dotenv pytest httpx
pip freeze > requirements.txt
```

`.gitignore` 至少包含：

```gitignore
.env
.venv/
__pycache__/
.pytest_cache/
*.pyc
```

`.env.example` 示例：

```dotenv
LLM_API_KEY=replace_with_your_key
LLM_BASE_URL=https://your-provider.example.com/v1
LLM_MODEL=replace_with_your_model
```

复制为 `.env` 后再填写真实值。`.env` 不应被提交。

---

# Day 1：Python 工程基础

## 1. 今日目标

学完后，你应能：

- 创建并激活虚拟环境。
- 使用函数、模块、类型标注和数据类。
- 主动抛出并处理异常。
- 编写不依赖编辑器的自动化测试。
- 解释 Python 中“可变对象”和“动态类型”的基本风险。

## 2. 与前端经验的对应关系

| Python | 可以类比的 JavaScript/TypeScript 概念 | 注意事项 |
|---|---|---|
| `list` | `Array` | 可变，支持索引、切片和推导式 |
| `dict` | `Map` 或普通对象 | 键必须可哈希 |
| `tuple` | 固定结构数组 | 通常不可变 |
| 类型标注 | TypeScript 类型 | 默认不在运行时自动校验 |
| `dataclass` | 带类型的数据对象 | 适合组织结构化数据 |
| `venv` | 项目级依赖隔离 | Python 包和解释器环境一起隔离 |
| `pytest` | Vitest/Jest | 自动发现测试并执行断言 |

关键区别：Python 类型标注主要服务于编辑器、阅读者和静态检查工具，不会因为写了 `str` 就自动拒绝所有运行时错误。

## 3. 核心语法示例

创建 `text_stats.py`：

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class TextStats:
    line_count: int
    char_count: int
    non_space_char_count: int


def analyze_text(text: str) -> TextStats:
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    cleaned = text.strip()
    if not cleaned:
        raise ValueError("text cannot be empty")

    return TextStats(
        line_count=len(cleaned.splitlines()),
        char_count=len(cleaned),
        non_space_char_count=sum(not char.isspace() for char in cleaned),
    )


if __name__ == "__main__":
    sample = "Python is useful.\nIt is widely used in AI applications."
    print(analyze_text(sample))
```

运行：

```bash
python text_stats.py
```

### 必须理解的细节

- `if __name__ == "__main__"`：只有直接运行文件时才执行，导入模块时不执行。
- `frozen=True`：生成只读的数据类实例，避免意外修改。
- `sum(not char.isspace() for char in cleaned)`：生成器逐项计算，不必先创建完整列表。
- 异常应该表达明确的问题，不要用一段宽泛的 `except Exception` 隐藏所有错误。

## 4. 添加测试

创建 `test_text_stats.py`：

```python
import pytest

from text_stats import analyze_text


def test_analyze_text() -> None:
    result = analyze_text("hello\nworld")

    assert result.line_count == 2
    assert result.char_count == 11
    assert result.non_space_char_count == 10


def test_empty_text_is_rejected() -> None:
    with pytest.raises(ValueError, match="cannot be empty"):
        analyze_text("   ")
```

执行：

```bash
pytest -q
```

## 5. 今日练习

### 必做

给命令行工具增加一个 `clamp_history` 函数：输入消息列表和最大条数，返回最后的若干条消息，不能修改原列表。

```python
def clamp_history(messages: list[dict], limit: int) -> list[dict]:
    if limit < 1:
        raise ValueError("limit must be positive")
    return messages[-limit:]
```

继续完成：

1. 为 `clamp_history` 写正常、空列表和非法 `limit` 三组测试。
2. 思考为什么 `return messages[-limit:]` 不会修改原列表。
3. 把 `dict` 换成更明确的类型，例如 `TypedDict` 或数据类。

### 挑战

增加命令行参数，让用户通过 `python text_stats.py README.md` 分析文件。要求处理文件不存在、空文件和非 UTF-8 文件。

## 6. 今日验收

- 能解释虚拟环境为什么重要。
- 能独立写出函数、类型标注和 pytest 测试。
- 测试全部通过。
- 能区分“语法错误”“运行时异常”和“断言失败”。

---

# Day 2：FastAPI、Pydantic 与异步接口

## 1. 今日目标

- 理解请求、路由、数据校验、响应和异常之间的关系。
- 使用 Pydantic 限制输入，而不是信任前端。
- 使用 FastAPI TestClient 测试接口。
- 知道什么时候该使用 `async def`。

## 2. 为什么 AI 应用常用 FastAPI

FastAPI 适合本课程的原因：

- 类型标注驱动请求校验和接口文档。
- 对异步网络调用支持良好。
- 可以方便地返回普通 JSON 或流式响应。
- 自动生成 OpenAPI 文档，便于前后端协作。

它不是模型框架，也不会提升模型能力。它负责的是应用工程层。

## 3. 编写第一个完整接口

创建 `app/schemas.py`：

```python
from typing import Literal

from pydantic import BaseModel, Field


class TransformRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    mode: Literal["upper", "lower", "reverse"] = "upper"


class TransformResponse(BaseModel):
    result: str
    original_length: int
```

创建 `app/main.py`：

```python
from fastapi import FastAPI

from app.schemas import TransformRequest, TransformResponse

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
    return TransformResponse(
        result=result,
        original_length=len(payload.text),
    )
```

启动：

```bash
uvicorn app.main:app --reload
```

访问：

- `http://127.0.0.1:8000/docs`：交互式接口文档。
- `http://127.0.0.1:8000/api/health`：健康检查。

## 4. 理解数据校验

尝试发送：

```json
{
  "text": "",
  "mode": "upper"
}
```

FastAPI 会返回校验错误。后端校验不能省略，因为调用者可能绕过你的前端。

在真实项目中还应考虑：

- 请求体大小限制。
- 字符串去除首尾空白后的长度。
- 字符串中的控制字符。
- 调用频率和身份认证。
- 错误响应是否会泄露内部信息。

## 5. 编写接口测试

创建 `tests/test_api.py`：

```python
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_transform_upper() -> None:
    response = client.post(
        "/api/transform",
        json={"text": "Hello", "mode": "upper"},
    )

    assert response.status_code == 200
    assert response.json()["result"] == "HELLO"


def test_transform_rejects_empty_text() -> None:
    response = client.post(
        "/api/transform",
        json={"text": "", "mode": "upper"},
    )

    assert response.status_code == 422
```

运行：

```bash
pytest -q
```

## 6. 什么时候使用 `async def`

```python
@app.get("/api/example")
async def example() -> dict[str, str]:
    return {"message": "async is useful for I/O-bound work"}
```

`async` 适合等待网络、数据库和模型 API 等 I/O 操作。它不会让 CPU 计算自动变快，也不能把同步阻塞库 magically 变成异步库。

如果你在一个异步接口中执行耗时同步操作，仍可能阻塞事件循环。第三天的模型 SDK 将使用异步客户端。

## 7. 今日练习

### 必做

1. 给 `TransformRequest` 增加 `strip_whitespace: bool = True`。
2. 在返回结果前根据该字段决定是否调用 `strip()`。
3. 为新增逻辑补充至少两组测试。
4. 在接口文档中分别测试合法输入、空字符串和非法模式。

### 挑战

自定义一个异常处理器，让校验错误保持结构清晰，但不要简单地把所有异常都改成 HTTP 200。

## 8. 今日验收

- 能说明 Pydantic 校验发生在业务逻辑之前。
- 能独立创建路由、请求模型和响应模型。
- 能解释 422 与 500 的区别。
- 所有测试无需启动浏览器即可运行。

---

# Day 3：LLM API、Token 与结构化输出

## 1. 今日目标

- 理解 system、user、assistant 三种消息角色。
- 理解 Token、上下文窗口、Temperature 和输出长度。
- 完成一次异步模型调用。
- 把模型返回的 JSON 解析并校验为 Python 对象。
- 正确处理密钥、空响应和非法 JSON。

## 2. 必需概念

### Token

Token 是模型处理文本的基本单位，不等于一个汉字、一个单词或一个字符。输入和输出通常都会消耗 Token，并影响费用、延迟和上下文容量。

工程建议：

- 不要无限制地把全部聊天记录发给模型。
- 不要把大段无关文档塞入提示词。
- 记录每次请求的模型、输入规模、输出规模和延迟。
- 使用服务商提供的 Token 统计或计算工具，不要仅凭字符数推断精确费用。

### 消息角色

- `system`：由开发者设置系统行为、边界和输出要求。
- `user`：用户输入。
- `assistant`：模型此前的回答，用于多轮上下文。

不要把用户输入拼进 system 指令后仍认为它是可信指令。用户内容始终应被视作不可信数据。

### Temperature

Temperature 影响生成的随机性，但不是“事实正确率”开关。需要稳定结构化输出时可以先使用较低值，同时仍要用程序校验结果。

## 3. 配置模型客户端

创建 `app/llm.py`：

```python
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
```

`lru_cache` 避免每次请求都重新创建客户端。配置缺失时应尽早暴露，但异常信息不能包含密钥。

## 4. 完成结构化摘要

创建 `structured_demo.py`：

```python
import asyncio
import json
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

from app.llm import get_client, get_model_name


class SummaryResult(BaseModel):
    summary: str = Field(min_length=1, max_length=500)
    keywords: list[str] = Field(default_factory=list, max_length=5)
    language: Literal["zh", "en", "other"]


async def summarize(text: str) -> SummaryResult:
    if not text.strip():
        raise ValueError("text cannot be empty")

    response = await get_client().chat.completions.create(
        model=get_model_name(),
        temperature=0.2,
        messages=[
            {
                "role": "system",
                "content": (
                    "你是文本分析器。只输出一个JSON对象，不要输出Markdown。"
                    "字段为summary、keywords、language。"
                    "keywords最多5项，language只能是zh、en或other。"
                ),
            },
            {"role": "user", "content": text},
        ],
    )

    content = response.choices[0].message.content
    if not content:
        raise RuntimeError("model returned an empty response")

    try:
        raw_data = json.loads(content)
        return SummaryResult.model_validate(raw_data)
    except (json.JSONDecodeError, ValidationError) as exc:
        raise RuntimeError("model returned an invalid structured result") from exc


if __name__ == "__main__":
    result = asyncio.run(
        summarize("请总结这段文字：流式响应能改善用户等待模型生成内容时的体验。")
    )
    print(result.model_dump_json(indent=2))
```

在 `backend` 目录运行：

```bash
python structured_demo.py
```

## 5. 为什么还需要 Pydantic

即使提示词要求 JSON，模型仍可能：

- 输出 Markdown 代码块。
- 缺少字段或增加无关字段。
- 返回错误的数据类型。
- 输出合法 JSON，但内容不符合业务约束。

因此“提示词约束”和“程序校验”不是二选一。若服务商支持原生 JSON Schema 或结构化输出能力，可以优先使用，但业务校验仍不可省略。

## 6. 今日练习

### 必做

1. 把摘要接口封装为 `POST /api/summarize`。
2. 请求模型限制输入为 1～10000 个字符。
3. 返回 `SummaryResult`，非法模型输出映射为 502，而不是假装成功。
4. 分别测试空输入、超长输入、模型返回空内容和模型返回非法 JSON。

### 挑战

增加一个 `strict` 模式：开启时只接受完全符合字段要求的结果；关闭时允许忽略额外字段。说明两种模式各自适合什么场景。

## 7. 今日验收

- 密钥没有出现在前端、日志和 Git 历史中。
- 能解释 Token 与字符的区别。
- 能解释为什么低 Temperature 不能保证事实正确。
- 能把非 JSON、缺字段和字段类型错误分别处理。
- 真实模型调用成功后，能保存一份输入和输出样例用于复盘。

---

# Day 4：SSE 流式响应与前端渲染

## 1. 今日目标

- 理解普通 JSON 响应与流式响应的区别。
- 使用 FastAPI StreamingResponse 逐段返回内容。
- 使用 fetch、ReadableStream 和 TextDecoder 消费 SSE。
- 使用 AbortController 停止生成。
- 正确处理完成事件、错误事件和跨行缓冲。

## 2. SSE 的基本格式

一个 SSE 消息通常以两个换行结束：

```text
data: {"type":"delta","text":"你好"}\n\ndata: {"type":"done"}\n\n
```

本课程使用 POST 请求发起生成，因此前端使用 `fetch` 读取流，而不是只支持 GET 的原生 `EventSource`。

注意：

- TCP 数据块不等于一条完整 SSE 消息。
- 一个数据块可能包含半条消息，也可能包含多条消息。
- 前端必须保留缓冲区，只有遇到完整分隔符后才解析。
- JSON 字符串化可以避免模型文本中的换行破坏自定义事件结构。

## 3. 增加对话模型

在 `app/schemas.py` 中增加：

```python
from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=8000)


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1, max_length=20)
```

客户端不能直接指定 system 角色，系统提示词由后端统一管理。

## 4. 后端流式生成

在 `app/llm.py` 中增加：

```python
from collections.abc import AsyncIterator


async def stream_chat(messages: list[dict[str, str]]) -> AsyncIterator[str]:
    stream = await get_client().chat.completions.create(
        model=get_model_name(),
        messages=messages,
        stream=True,
    )

    async for chunk in stream:
        if not chunk.choices:
            continue
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta
```

在 `app/main.py` 中增加：

```python
import asyncio
import json
import logging

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from app.llm import stream_chat
from app.schemas import ChatRequest

logger = logging.getLogger(__name__)


def sse_event(payload: dict) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


@app.post("/api/chat/stream")
async def chat_stream(payload: ChatRequest) -> StreamingResponse:
    messages = [
        {
            "role": "system",
            "content": "你是一个简洁、可靠的AI助手。不知道时明确说明。",
        },
        *[message.model_dump() for message in payload.messages],
    ]

    async def generate():
        try:
            async for text in stream_chat(messages):
                yield sse_event({"type": "delta", "text": text})
            yield sse_event({"type": "done"})
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("chat stream failed")
            yield sse_event(
                {"type": "error", "message": "生成失败，请稍后重试"}
            )

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
```

不要把完整异常栈发送给前端。详细错误只进入受控日志。

## 5. 前端流式读取

创建 `frontend/src/api/chat.ts`：

```typescript
export type ChatEvent =
  | { type: "delta"; text: string }
  | { type: "done" }
  | { type: "error"; message: string };

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

interface StreamChatOptions {
  messages: ChatMessage[];
  signal: AbortSignal;
  onEvent: (event: ChatEvent) => void;
}

export async function streamChat(options: StreamChatOptions): Promise<void> {
  const response = await fetch("/api/chat/stream", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ messages: options.messages }),
    signal: options.signal,
  });

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  if (!response.body) {
    throw new Error("Response body is empty");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    buffer = buffer.replace(/\r\n/g, "\n");

    let separatorIndex = buffer.indexOf("\n\n");
    while (separatorIndex !== -1) {
      const rawEvent = buffer.slice(0, separatorIndex);
      buffer = buffer.slice(separatorIndex + 2);

      const data = rawEvent
        .split("\n")
        .filter((line) => line.startsWith("data:"))
        .map((line) => line.slice(5).trimStart())
        .join("\n");

      if (data) {
        options.onEvent(JSON.parse(data) as ChatEvent);
      }

      separatorIndex = buffer.indexOf("\n\n");
    }
  }

  buffer += decoder.decode();
  if (buffer.trim()) {
    throw new Error("Stream ended with an incomplete event");
  }
}
```

这段代码最重要的不是 UI，而是理解：**网络流可以在任何位置断开，解析器必须先处理不完整数据。**

## 6. 接入 React 状态

```tsx
import { useRef, useState } from "react";

import { streamChat } from "./api/chat";

export function ChatDemo() {
  const [answer, setAnswer] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const controllerRef = useRef<AbortController | null>(null);

  async function send() {
    const controller = new AbortController();
    controllerRef.current = controller;
    setAnswer("");
    setError("");
    setLoading(true);

    try {
      await streamChat({
        messages: [{ role: "user", content: "用三句话解释SSE" }],
        signal: controller.signal,
        onEvent: (event) => {
          if (event.type === "delta") {
            setAnswer((current) => current + event.text);
          } else if (event.type === "error") {
            setError(event.message);
          }
        },
      });
    } catch (cause) {
      if (!controller.signal.aborted) {
        setError(cause instanceof Error ? cause.message : "未知错误");
      }
    } finally {
      setLoading(false);
      controllerRef.current = null;
    }
  }

  return (
    <main>
      <button onClick={send} disabled={loading}>发送</button>
      <button onClick={() => controllerRef.current?.abort()}>停止</button>
      <pre>{answer}</pre>
      {error && <p role="alert">{error}</p>}
    </main>
  );
}
```

生产项目中还应处理重复点击、组件卸载、旧请求覆盖新请求和 Markdown 安全渲染。

## 7. 本地联调

开发时有两种常见方式：

1. 前端开发服务器代理 `/api` 到 FastAPI。
2. FastAPI 配置 CORS，只允许明确的前端开发地址。

不要为了省事在生产环境中随意放开所有来源，也不要把 API Key 写在 Vite 的 `VITE_` 变量中。

## 8. 今日练习

### 必做

1. 实现发送、停止和重新生成。
2. 模拟网络错误，确保页面能恢复并再次发送。
3. 测试模型一次返回大量文本时是否出现重复或丢失。
4. 检查快速连续点击发送是否产生竞态。

### 挑战

给事件增加唯一 `requestId`，前端只渲染当前请求的事件。解释为什么仅靠 `loading` 不能完全解决并发问题。

## 9. 今日验收

- 首段内容出现时不必等待整段回答完成。
- 停止后不再继续更新 UI。
- 流式响应中途失败时有明确错误状态。
- 前端解析器能处理一个数据块包含多条事件的情况。
- 后端日志不记录密钥。

---

# Day 5：多轮上下文、超时、重试与日志

## 1. 今日目标

- 把单轮调用升级为有边界的多轮对话。
- 理解上下文变长带来的费用、延迟和遗忘问题。
- 区分可以重试和不应自动重试的情况。
- 为一次生成记录请求 ID、延迟、状态和错误类型。

## 2. 多轮对话的本质

模型不会自动记住你的上一次 HTTP 请求。应用需要把历史消息再次发送给模型。

简单策略：

```python
def build_messages(
    history: list[dict[str, str]],
    question: str,
    max_turns: int = 6,
) -> list[dict[str, str]]:
    if not question.strip():
        raise ValueError("question cannot be empty")

    system_message = {
        "role": "system",
        "content": "你是一个简洁、可靠的AI助手。不知道时明确说明。",
    }
    recent_history = history[-max_turns * 2 :]

    return [
        system_message,
        *recent_history,
        {"role": "user", "content": question},
    ]
```

这只是入门策略。生产环境还应：

- 按 Token 而非消息条数控制长度。
- 保证消息顺序和角色配对合理。
- 对超长历史做摘要或检索。
- 防止用户伪造 assistant/system 内容影响权限判断。
- 明确历史保存在哪里、保存多久以及如何删除。

## 3. 超时与重试

适合重试的典型情况：

- 临时网络连接失败。
- 明确的临时服务不可用。
- 限流响应且服务商建议稍后重试。

不应盲目重试：

- 请求校验失败。
- 密钥错误。
- 模型名称错误。
- 已经流式输出了一部分内容后直接从头拼接。
- 未来可能产生副作用的工具调用。

指数退避示意：

```python
import asyncio


async def retry_delay(attempt: int) -> None:
    delay = min(0.5 * (2 ** attempt), 4.0)
    await asyncio.sleep(delay)
```

真实实现还应加入随机抖动，并遵守服务商返回的等待时间。为每次请求设置明确超时，不能让用户无限等待。

## 4. 日志应该记录什么

建议记录：

- 请求 ID。
- 模型名称。
- 开始时间、首 Token 延迟和总延迟。
- 输入/输出 Token 数量；以服务商返回数据为准。
- 成功、取消、超时、限流或服务错误等状态。
- 异常类型和受控错误栈。

默认不记录：

- API Key 和 Authorization 请求头。
- 完整敏感对话。
- 个人身份信息。
- 未脱敏的生产文档。

## 5. 前端状态建议

至少区分：

```text
idle -> loading -> streaming -> success
                   |-> stopped
                   |-> error
```

不要把所有状态塞进一个布尔值。`loading=true` 无法表达“已经收到部分内容但随后失败”。

## 6. 今日练习

### 必做

1. 将历史限制为最近 6 轮，写测试证明旧消息不会继续发送。
2. 增加 60 秒以内的请求超时，并给出用户可理解的提示。
3. 为每次请求生成 UUID，前后端日志使用同一请求 ID。
4. 测试“收到部分内容后失败”的界面状态。
5. 实现重新生成：必须明确它是新请求，不能把新答案直接拼在旧答案后。

### 挑战

增加历史摘要功能，但先写清摘要失败、摘要丢失信息和摘要不断增加 Token 的风险。

## 7. 今日验收

- 连续提问能利用最近历史。
- 历史不会无限增长。
- 超时、停止、重新生成和失败是不同状态。
- 能通过请求 ID 串起一次调用的日志。
- 没有对所有异常进行无条件重试。

---

# Day 6：自动化测试、重构与项目文档

## 1. 今日目标

- 不消耗真实模型费用也能测试流式接口。
- 将模型调用、HTTP 接口和前端渲染解耦。
- 为关键路径和异常路径写测试。
- 完成别人能够照着运行的 README。

## 2. 使用假模型流测试后端

在 `tests/test_api.py` 中增加：

```python
import asyncio

from fastapi.testclient import TestClient

from app import main


async def fake_stream(messages):
    yield "你好"
    yield "，世界"


def test_fake_stream() -> None:
    async def collect_chunks() -> list[str]:
        chunks = []
        async for chunk in fake_stream([]):
            chunks.append(chunk)
        return chunks

    assert asyncio.run(collect_chunks()) == ["你好", "，世界"]


def test_chat_stream(monkeypatch) -> None:
    monkeypatch.setattr(main, "stream_chat", fake_stream)

    with TestClient(main.app).stream(
        "POST",
        "/api/chat/stream",
        json={"messages": [{"role": "user", "content": "你好"}]},
    ) as response:
        body = "".join(response.iter_text())

    assert response.status_code == 200
    assert "你好" in body
    assert "，世界" in body
    assert '"type": "done"' in body
```

这里使用 `asyncio.run` 测试异步生成器，不需要额外安装异步测试插件。重点是使用 `monkeypatch` 替换模型调用，避免测试访问真实 API。

继续增加：

```python
async def broken_stream(messages):
    yield "部分内容"
    raise RuntimeError("simulated provider failure")


def test_chat_stream_error(monkeypatch) -> None:
    monkeypatch.setattr(main, "stream_chat", broken_stream)

    with TestClient(main.app).stream(
        "POST",
        "/api/chat/stream",
        json={"messages": [{"role": "user", "content": "你好"}]},
    ) as response:
        body = "".join(response.iter_text())

    assert "部分内容" in body
    assert '"type": "error"' in body
    assert "simulated provider failure" not in body
```

最后一个断言用于确认内部错误详情没有泄露给前端。

## 3. 推荐测试清单

### 后端

- 请求缺少消息时返回 422。
- 消息超过数量或长度限制时返回 422。
- 正常流包含 delta 和 done。
- 模型流中途失败时返回 error。
- 客户端不能注入 system 消息。
- 历史裁剪符合规则。
- 配置缺失时错误不包含敏感信息。

### 前端

- delta 会追加文本而不是覆盖此前内容。
- done 后进入成功状态。
- error 后保留必要上下文并允许重试。
- abort 后不再更新答案。
- 连续发送时旧请求不能覆盖新请求。
- 不完整事件不会被提前解析。

## 4. 重构检查

- `main.py` 是否堆积了所有模型调用细节？
- 前端是否知道 API Key 或服务商专用配置？
- 是否所有异常都被同一个宽泛提示掩盖？
- 是否可以通过替换一个函数完成模型 Mock？
- 是否存在复制粘贴的消息构造逻辑？
- 是否有超过当前需求的新抽象？

本周做到“边界清晰”即可，不需要为了架构而架构。

## 5. README 必须包含

1. 项目截图或演示链接。
2. 一句话说明解决什么问题。
3. 功能列表和明确的不支持项。
4. 技术栈。
5. 架构图。
6. 本地安装、环境变量和启动命令。
7. 测试命令。
8. 一次调用的生命周期说明。
9. 已知限制：历史裁剪、安全、费用、部署等。
10. 后续计划：RAG、评测、工具调用等。

推荐架构描述：

```text
浏览器
  -> POST /api/chat/stream
  -> FastAPI 校验与构造消息
  -> 模型服务商流式接口
  -> FastAPI SSE 事件
  -> 前端缓冲解析与增量渲染
```

## 6. 今日练习

### 必做

1. 在没有真实 API Key 的环境中运行全部单元测试。
2. 找一个没有看过项目的人，只提供 README，让对方尝试启动。
3. 删除无效注释和重复代码，但保留解释关键取舍的注释。
4. 把最终依赖写入 `requirements.txt`。

### 挑战

用 GitHub Actions 或其他 CI 工具运行 pytest，确保提交后自动测试。

## 7. 今日验收

- 测试不访问真实模型。
- 正常与异常流均有覆盖。
- README 可让新用户从零启动项目。
- 仓库中搜索不到真实密钥。
- 项目结构能解释清楚，不依赖“教程就是这么写的”。

---

# Day 7：部署、演示与复盘

## 1. 今日目标

- 让项目在本地之外可复现运行。
- 正确配置生产环境变量和跨域。
- 录制一个能突出工程能力的短 Demo。
- 对照本周目标查漏补缺，而不是继续加功能。

## 2. 一个基础 Dockerfile

在 `backend/Dockerfile` 中写入：

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

ENV PYTHONUNBUFFERED=1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

构建和运行：

```bash
docker build -t week1-ai-chat .
docker run --env-file .env -p 8000:8000 week1-ai-chat
```

不同部署平台可能要求监听平台提供的端口。部署时以平台文档为准，并确保应用监听 `0.0.0.0`，而不是只监听 `127.0.0.1`。

## 3. 上线前检查

- `.env` 没有进入镜像或 Git 仓库。
- 生产密钥配置在平台的密钥管理中。
- CORS 只允许真实前端域名。
- 请求体、消息数量和输出长度有限制。
- 有请求超时和基础限流。
- 健康检查不调用付费模型。
- 错误页不展示内部异常栈。
- 平台不会意外缓冲 SSE；若响应被缓冲，检查代理配置。
- 前端停止生成后，后端是否收到取消信号，按实际链路验证。
- 已设置模型调用预算或消费告警。

## 4. 三分钟 Demo 脚本

### 第一段：问题与架构，约 30 秒

说明为什么做这个项目，以及浏览器、FastAPI 和模型服务商之间的关系。

### 第二段：核心功能，约 60 秒

演示：

1. 发起多轮对话。
2. 流式输出和停止生成。
3. 重新生成。
4. 一次可恢复的失败场景。

### 第三段：工程质量，约 60 秒

展示：

- 请求校验。
- 假模型流测试。
- 请求 ID 与日志。
- 历史裁剪。
- 错误信息不泄露内部细节。

### 第四段：限制与下一步，约 30 秒

主动说明当前历史管理较简单、缺少系统化模型评测，下周将通过 RAG 和评测集解决“依据资料回答”的问题。

## 5. 今日复盘问题

用自己的话回答：

1. 为什么不能把模型密钥放在前端？
2. 为什么流式前端需要缓冲区？
3. 为什么停止和重试是不同状态？
4. 为什么历史消息不能无限传递？
5. 为什么测试模型接口时不应访问真实 API？
6. 为什么低 Temperature 仍需要结构化校验？
7. 哪个 bug 最能体现你的工程能力？你是如何定位和验证修复的？

## 6. 今日验收

- 项目可以部署或至少通过 Docker 干净复现。
- 有一段三分钟以内的演示。
- README 中包含架构、测试、限制和后续计划。
- 能脱稿讲清一次流式请求的完整链路。
- 不再增加新框架或新功能。

---

## 三、综合练习：从零重做核心链路

完成七天后，保留原项目作为参考，新建一个空目录，在不看旧代码的情况下完成以下任务：

1. 创建 FastAPI 项目和健康检查。
2. 定义对话请求模型，拒绝空消息和客户端 system 角色。
3. 用一个假的异步生成器返回三个文本片段。
4. 将片段包装为 JSON SSE 事件。
5. 前端读取流并处理跨数据块事件。
6. 实现停止、失败和重新生成。
7. 替换假生成器为真实模型调用。
8. 补齐测试和 README。

建议在 4 小时内完成。若某一步严重依赖旧代码，它就是下一周需要继续巩固的薄弱点。

---

## 四、常见报错排查

| 现象 | 优先检查 |
|---|---|
| `python` 或 `py` 找不到 | Python 是否安装，PATH 是否配置，重新打开终端 |
| 激活环境后包仍找不到 | 当前解释器是否为 `.venv`，使用 `python -m pip` 安装 |
| `ModuleNotFoundError: app` | 是否在 `backend` 目录启动，包内是否有 `__init__.py` |
| FastAPI 返回 422 | 请求字段、类型、长度和 JSON 结构是否符合模型 |
| 模型返回 401 | 密钥、请求头、服务商账户和权限是否正确 |
| 模型返回 404 | Base URL、接口路径和模型名称是否匹配服务商 |
| 页面一次性显示全部内容 | 后端是否真正流式返回，代理是否缓冲，前端是否等待完整文本 |
| SSE 偶发 JSON 解析失败 | 是否按数据块直接 JSON.parse，而没有处理跨块缓冲 |
| 停止后 UI 仍更新 | AbortController 是否绑定请求，旧请求回调是否仍在写状态 |
| 测试产生模型费用 | 是否仍有测试调用真实 SDK，Mock 是否作用在正确模块 |
| Docker 内无法访问服务 | 是否监听 `0.0.0.0`，端口映射是否正确 |
| 生产环境跨域失败 | 前端域名、协议和端口是否与 CORS 配置完全一致 |

---

## 五、自测题

先独立作答，再看后面的参考答案。

1. Python 类型标注与 Pydantic 运行时校验有什么区别？
2. 为什么模型密钥不能通过前端环境变量暴露？
3. system、user、assistant 分别表示什么？
4. Token 是否等于字符数？为什么这会影响历史管理？
5. 为什么不能只依赖提示词保证 JSON 合法？
6. SSE 中的一个网络数据块是否一定对应一条完整事件？
7. 为什么本课程使用 fetch 而不是原生 EventSource？
8. `TextDecoder.decode(value, { stream: true })` 中的 `stream` 有什么意义？
9. 多轮对话是否意味着模型自动记住了此前请求？
10. 为什么已经输出部分内容后，不适合简单自动重试并追加？
11. 为什么单元测试要 Mock 模型调用？
12. 首 Token 延迟和总延迟分别反映什么？
13. 为什么健康检查不应调用真实模型？
14. 为什么生产环境要限制请求体、消息数量和输出长度？
15. 一个可展示的 AI 项目为什么还需要失败分析和已知限制？

## 参考答案

1. 类型标注主要服务开发和静态检查；Pydantic 在边界处解析并校验实际数据。
2. 前端代码和环境变量最终会发送到浏览器，任何用户都可能读取并滥用密钥。
3. system 是开发者设定的系统行为，user 是用户输入，assistant 是模型此前回答。
4. 不等于。Token 决定上下文容量和主要计费规模，单纯限制字符不能精确控制 Token。
5. 模型可能输出额外文本、缺字段或错误类型，必须解析并进行业务校验。
6. 不一定。网络可以在任意位置切分，前端必须缓存不完整事件。
7. 原生 EventSource 主要面向 GET；本项目需要 POST JSON 请求体并读取流。
8. 它让解码器保留跨数据块的不完整多字节字符状态，避免乱码。
9. 不是。应用通常需要把历史消息随新请求再次发送。
10. 可能产生重复文本，也难以判断用户看到的是旧答案还是新答案，应把重新生成视为新请求。
11. 避免费用和网络不确定性，同时能稳定构造正常、非法输出和中途失败等场景。
12. 首 Token 延迟反映用户多久看到响应，总延迟反映整次生成需要多久。
13. 健康检查应高频、低成本地证明服务自身可用，不应依赖外部付费服务。
14. 防止资源滥用、异常费用、过长等待和上下文超限。
15. 真实系统必然有边界；能说明失败场景和验证方法比只展示成功路径更能体现工程能力。

---

## 六、本周评分表

每项 0～2 分：0 表示没完成，1 表示照着教程完成，2 表示能独立实现并解释。

| 能力 | 得分 |
|---|---:|
| Python 环境、函数、类型和异常处理 | /2 |
| FastAPI 路由与 Pydantic 校验 | /2 |
| 模型 API 与密钥管理 | /2 |
| 结构化输出解析与校验 | /2 |
| 后端 SSE 流式响应 | /2 |
| 前端缓冲解析和增量渲染 | /2 |
| 停止、失败和重新生成 | /2 |
| 多轮历史与长度控制 | /2 |
| 自动化测试与模型 Mock | /2 |
| README、部署和项目讲解 | /2 |

建议标准：

- 16～20 分：达到本周目标，可以进入 RAG 学习。
- 11～15 分：可以前进，但应补做薄弱项。
- 0～10 分：不要急着堆 RAG 框架，先把流式调用链路重做一遍。

---

## 七、官方资料与后续衔接

学习时优先查官方文档：

- Python 教程：https://docs.python.org/3/tutorial/
- FastAPI：https://fastapi.tiangolo.com/
- Pydantic：https://docs.pydantic.dev/
- OpenAI Python SDK：https://github.com/openai/openai-python
- MDN Streams API：https://developer.mozilla.org/en-US/docs/Web/API/Streams_API
- MDN AbortController：https://developer.mozilla.org/en-US/docs/Web/API/AbortController

下周进入 RAG 前，只需要额外预习两个概念：

1. Embedding：把文本映射为可用于相似度计算的向量。
2. 检索增强生成：先找到相关资料，再让模型依据资料生成答案。

不要提前安装一堆 RAG 框架。下周将从文档、切分、检索、引用和评测集一步步实现。
