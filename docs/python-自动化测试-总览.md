# Python 自动化测试：总览

测试要用 Python 驱动用例。各端提供可调用的封装，而不是把业务前端嵌进后端。

细节看专文：[工作流](./python-工作流-自动化测试驱动方案.md) · [车辆实时](./python-车辆实时-自动化测试驱动方案.md)

## 1. 结论

| 产品 | Python 怎么调 | 前端交什么 | 对外工时 |
| --- | --- | --- | --- |
| 工作流 | JSPyBridge 保一个 Node 会话；同一份 `WorkFlowManager` | 无头跑 Manager + 登录 API + `wf-bridge.js` + 对照表 | 约 **6 周** |
| 车辆实时 | 只调现有 REST，不上桥 | `carsim.ts` 契约、nodePath 对照、黄金路径 | 约 **3 周** |

共用包名建议 `ps_cae_test`（`workflow` / `carsim`）。两边都用 **账号密码登录**，token 不作为 SDK 入参。

**编图规则**在前端 `WorkFlowManager`（端口能否连、单输入、不成环、成组、PFC、`checkCanRun`），不是求解器。只改 canvas JSON 或只调 REST 存图，可能画出界面上连不上的图。需要动态搭图时走工作流桥，不要手搓 JSON。

## 2. 登录（两边一样）

测试环境不一定能拿到可注入的 Bearer。

- Python 只传云端 `baseUrl` + 用户名密码
- 走现有 [`user.ts`](../src/services/user.ts)：公钥 → RSA → `/auth/signin` → 自动 refresh → `logout`
- 工作流：token 留在 Node 内存，默认不回传 Python
- 车辆：HTTP 客户端自己维持会话，同样先 `login`，不要假设 CI 能塞 token
- 只要账号密码；不做邮箱验证码、SSO、双因子（测试账号关掉 2FA）

## 3. 分工（人力主要是前端 JS）

前端不必交完整 pytest 工程。

| 谁 | 交什么 |
| --- | --- |
| 前端 | 工作流：Node/jsdom + `login`/`logout` + bridge + 对照表。车辆：URL/字段契约 + 2～3 条黄金路径 |
| 测试 | 改 tpl、薄 Python、`ps_cae_test` 打包与 CI |

不要让前端负责：pytest 插件、全量 L0 改写、用户侧 Python 发行版。说明用 **场景索引 + JSDoc + 配置对照表**，不要按每个后端 URL 再抄 Wiki。

JSPyBridge 的工作量在 JS（抽出 Manager、stub、打包 Node）。Python 侧基本是 `from javascript import require`。测试机没有 Node 18+ 就跑不了工作流桥。

## 4. 给用户（已确认）

可行。交互是：贴脚本 → **等跑完** → 再操作界面。不是边点界面边跑。

产品要补：脚本对话框、执行期锁编辑、结束后各刷新一次（工作流 `openWorkflow`，车辆 `updateExperimentData`）。不必执行中逐条同步画布。

给用户的不要发 JSPyBridge 无头进程。对外再做版本、权限、限流。

脚本默认改的是云端数据。浏览器里那份 React 单例，测试 Node / 后端 Python 都碰不到。跑完刷新即可。若必须立刻改「当前打开页」的内存，只能 WebChannel / 页内 JS，不是这条测试桥。

用户输入框里的脚本最终跑在后端、CS 还是页内，**尚未拍板**；不影响测试方案。

## 5. 用不用 JSPyBridge（已拍板）

桥 = Python `require()` 拉起本机 Node 调 JS。进不了浏览器，也对不上用户正在看的那份 state。

| 场景 | 用桥？ |
| --- | --- |
| 车辆配置 / 本地求解 / 砍 GUI 耗时 | 不用 |
| 工作流动态加节点、连线、编图规则与前端一致 | **用**（测试机 Node） |
| 用户脚本框 + 跑完刷新 | 不用（除非执行环境有 Node 且脚本自己要搭图） |

一句话：只有「Python 在装了 Node 的机器上跑，又必须复用前端 `WorkFlowManager` 编图，且不要求改用户当前页内存」时才用桥。
