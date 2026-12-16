# 前端工程师 AI 应用转型：四周教材总目录

> 来源：本目录 `raw/` 下的四周教材与 OpenAI 补充文章。
>
> 学习设定：每天至少 4 小时，以项目驱动完成 4 周冲刺。
>
> 主栈：Python、FastAPI、Pydantic、DeepSeek Chat Completions、本地 Embedding、React/Vue＋TypeScript、pytest、Docker。

## 一、教材清单

| 周次 | 教材 | 核心主题 | 最终成果 |
|---|---|---|---|
| 第 1 周 | [Python、FastAPI 与 LLM 流式对话](raw/week1-ai-application-textbook.md) | Python、接口校验、模型 API、SSE、多轮上下文、Mock、部署 | 可运行的流式 AI 对话应用 |
| 第 2 周 | [RAG 知识库、引用、拒答与系统评估](raw/week2-rag-evaluation-textbook.md) | 本地 Embedding、NumPy 检索、DeepSeek 生成、引用、Hit Rate、MRR、答案评审 | 有来源、有拒答、有评测的知识库 |
| 第 3 周 | [受控 Agent、工具调用与生产工程](raw/week3-agent-production-textbook.md) | Tool Calls、有限步循环、状态机、人工确认、幂等、安全、日志与故障注入 | 可控、可测试的工具型 Agent |
| 第 4 周 | [AI 综合项目、上线、作品集与求职](raw/week4-capstone-career-textbook.md) | 垂直切片、前端 AI 交互、测试评测、部署恢复、演示、简历和面试 | 可用于求职的 AI 前端研发助手 |

补充阅读：

- [用 OpenAI API 编写 AI 编程助手：Python 从零实战](raw/openai-python-coding-guide.md)。
- 该补充文章使用 OpenAI Responses API；当前四周主线使用 DeepSeek Chat Completions，两套响应解析方式不要混用。

## 二、推荐学习顺序

```text
模型调用与流式应用
        ↓
RAG：检索资料、引用、拒答与评估
        ↓
Agent：受控工具、权限、确认与失败恢复
        ↓
综合项目：整合、部署、评测、作品集与求职
```

每周遵循同一节奏：

1. 先读当天目标和核心概念。
2. 独立编写代码，不只复制。
3. 为正常、边界和异常路径写测试。
4. 留下可运行成果和复盘。
5. 周末完成验收，不提前堆下一周框架。

## 三、四周最终验收

完成全部教材后，应拥有一个能够证明以下能力的项目：

- Python/FastAPI 后端和 DeepSeek 调用。
- SSE 流式输出、停止、失败恢复和旧请求隔离。
- 文档切分、向量检索、引用与无答案拒答。
- Hit Rate、MRR、答案评审和拒答阈值实验。
- Tool Calls、参数校验、有限步与工具白名单。
- 服务端人工确认、取消、过期和幂等。
- 日志、请求 ID、超时、资源限制和故障注入。
- 在线 Demo 或可靠复现方式。
- README、架构图、技术文章、三分钟视频和真实简历条目。
- 60 秒自我介绍、5 分钟项目讲解和定向投递记录。

## 四、重要学习纪律

- 不并行切换 Node 与 Python 主线。
- 不在第一周学习多个模型框架。
- 不在第二周急着用向量数据库代替检索原理。
- 不在第三周开放任意 Shell、文件或生产权限。
- 不在第四周继续增加多 Agent、微调或复杂基础设施。
- 不把模型生成代码直接执行。
- 不把密钥放到前端、日志或公开仓库。
- 不把一次成功演示当成质量证明。
- 不编造评测指标、性能数据和简历成果。

## 五、四周之后的两条路线

### AI 应用/全栈方向

继续学习 PostgreSQL/pgvector、混合检索、Rerank、增量索引、真实第三方工具、权限、缓存、任务队列和可观测性，通过真实用户反馈迭代项目。

### 模型/算法方向

继续学习数学基础、机器学习、Scikit-learn、PyTorch、Transformer、Hugging Face、小规模微调与论文复现。

两条路线可以有交集，但下一阶段只设一个最高优先级。
