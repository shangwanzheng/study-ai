# AGENTS.md

## 项目目标

**Teeth Skills**：一个 Skill 商店，展示我们自己的 Skill，并探索售卖与交付方式。
首版范围、账号、支付、投稿、支持工具、技术框架**均未确定**，不要自行假设；需要时先向我确认并记录到对应文档。

## 长期规则

1. 本文件只做入口。详细内容写进对应文档，这里只放链接。
2. 只链接真实存在的文件；未生成的资料只写计划位置。不要提前创建空文件。
3. 同一内容只维护一处，其他地方链接过去。
4. `docs/references/raw/` 下的原始资料保持原样；整理结果必须标明来源。
5. 未经我明确要求，不执行 Git 提交、推送、部署。
6. 用简体中文回复。

## 已有资料

| 位置 | 内容 |
|------|------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | 系统架构入口（当前未定） |
| [docs/product-specs/README.md](docs/product-specs/README.md) | 产品需求索引 |
| [docs/design-docs/README.md](docs/design-docs/README.md) | 技术设计索引 |
| [docs/exec-plans/README.md](docs/exec-plans/README.md) | 执行计划索引 |
| [docs/references/README.md](docs/references/README.md) | 参考资料索引（含 `raw/` 下的原始教材） |
| [README.md](README.md) | 早期自学实验台说明（与 Teeth Skills 的关系待定） |

另有早期练习代码：`backend/`、`frontend/`，是否沿用待定，新任务不要默认以它们为基础。

## 任务先读什么

| 任务 | 先读 |
|------|------|
| 明确范围、需求、验收条件 | `docs/product-specs/README.md` |
| 技术方案、取舍 | `ARCHITECTURE.md`、`docs/design-docs/README.md` |
| 开始或继续开发 | `docs/exec-plans/README.md`（看 `active/`），再读对应 spec 和 design |
| 查技术背景、外部资料 | `docs/references/README.md` |
| 接手上一次会话 | `docs/handoffs/` 中最新一份（若已存在） |
| 做 UI 原型 | 对应 product-spec，再看 `demos/ui/`（若已存在） |

## 后续文档存放约定

| 内容 | 位置 | 状态 |
|------|------|------|
| 产品需求、流程、验收 | `docs/product-specs/<主题>.md` | 目录已有 |
| 技术设计与取舍依据 | `docs/design-docs/<主题>.md` | 目录已有 |
| 进行中 / 已完成计划 | `docs/exec-plans/active/`、`completed/` | 目录已有 |
| 技术债 | `docs/exec-plans/tech-debt-tracker.md` | 有需要时建 |
| 生成类文档 | `docs/generated/` | 目录已有，暂空 |
| 原始参考资料 | `docs/references/raw/` | 已有 |
| 整理后的参考 | `docs/references/<主题>.md`，头部注明来源 | 按需 |
| 会话交接记录 | `docs/handoffs/YYYY-MM-DD-<主题>.md` | 按需 |
| UI Demo | `demos/ui/<主题>/`，与正式前端 `frontend/` 分开 | 按需 |
| 其他（DESIGN、SECURITY 等） | `docs/` 根目录 | 真正需要时再建 |

详细维护规则见 `.cursor/rules/docs-organization.mdc`。
