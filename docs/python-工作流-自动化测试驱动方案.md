# 工作流：自动化测试驱动方案

相关：[总览](./python-自动化测试-总览.md) · [车辆实时](./python-车辆实时-自动化测试驱动方案.md)

## 1. 结论

用 **同一份** [`WorkFlowManager`](../src/mgr/flow/workflow/workflowManager.ts)，不要再写一套抄 URL 的 HTTP Client。

| 谁 | 做什么 |
| --- | --- |
| 前端 | Manager 能在 Node/jsdom 跑；SDK 提供账号密码 **登录/登出**；薄封装 `wf-bridge.js`；配置对照表 |
| 测试 | [JSPyBridge](https://github.com/extremeheat/JSPyBridge) `require` 该 bridge：先 `login`，再同一会话里多次 `add_node` / `connect` / `run` |

Python 改的是 **另一份** Manager（云端数据）。用户脚本跑完刷新页面即可，不必改当前 React state。

整组运行：`runWorkflow('pidWorkflow', 'group_21')` → `POST /workflow/workflow/start`，`moduleId=21`，`mode=pid`。

## 2. 架构

```mermaid
flowchart LR
  py[Python用例]
  bridge[wf-bridge.js]
  auth[user.ts登录]
  mgr[WorkFlowManager]
  svc[workflow.ts]
  api[云端REST]
  ui[React页面]
  py -->|"require 保会话"| bridge
  bridge --> auth
  auth --> api
  bridge --> mgr
  ui --> mgr
  mgr --> svc
  svc --> api
```

- 页面和 Node 都 `WorkFlowManager.getInstance()`
- 业务 URL 只写在 [`src/services/workflow.ts`](../src/services/workflow.ts)
- 登录复用 [`src/services/user.ts`](../src/services/user.ts)，bridge 不再抄 `/auth/signin`
- 编图规则（端口、单输入、不成环、成组、PFC、`checkCanRun`）都在 Manager 里

`baseUrl` 是云端 API 根路径（与 `API_BASE_URL` 同类），不是「SDK 服务地址」。

一次 `require` 拉起一个 Node 进程，单例活到 Python 结束。subprocess 每次新进程会丢内存图，不适合多次 `add_node`。环境：Node 18+，`pip install javascript`。

## 3. 登录

测试侧不一定能注入 token。Python 只传 `baseUrl` + 账号密码；token 留在 Node 内存，自动 refresh，**默认不回传 Python**。只要账号密码，不做邮箱验证码 / SSO。测试账号关掉双因子。

与页面 [`accountLogin`](../src/pages/login/index.tsx) 同一条链：

1. `getPubKey()` → `GET /auth/pub/info`（RSA 公钥 + `csrf-token`）
2. `rsaEncode(pubKey, JSON.stringify({ username, password }))`
3. `login(...)` → `POST /auth/signin`
4. 写入内存 Token 存储；之后 `request` 带 `Authorization`
5. 过期 → `refreshToken()` → `POST /auth/login/refresh`；失败则会话失效（Node 里不要跳转 `/login`）
6. `logout()` → `GET /auth/signout`

`create` 之后、`login` 之前的业务调用应失败。Node 里 uuid / mac 用固定桩即可。

## 4. 调用示例

```python
from javascript import require

wf = require("./dist/wf-bridge.js").create({"baseUrl": API})
wf.login(USER, PASSWORD)
wf.open(123, "autotest")
doe = wf.add_node("DOE", {"x": 20, "y": 30})
proxy = wf.add_node("ApproximateModel", {"x": 200, "y": 30})
wf.connect(doe["outResult"], proxy["inData"])
wf.save()
wf.run_group(wf.group_id())
assert wf.wait_status(wf.group_id(), "FINISHED", 600)["status"] == "FINISHED"
wf.logout()
```

```text
create({ baseUrl })
login → 内存 token
open        → GET  /workflow/workflow/canvas
add_node ×N → 内存图 + 编图规则
connect / save → POST /workflow/workflow
run_group   → checkCanRun → POST start（mode=pid）
wait_status → GET  /workflow/workflow/instances
logout
```

```js
// dist/wf-bridge.js — 前端维护，不要复制 URL
function create({ baseUrl }) {
  injectRequest({ baseURL: baseUrl, getToken: () => memoryTokenStore.getAccessToken() })
  const mgr = WorkFlowManager.getInstance()
  return {
    login: (user, password) => json(/* getPubKey + rsaEncode + login + saveToken */),
    logout: () => json(/* userLogout + clear store */),
    open: (id, name) => json(mgr.openWorkflow(id, name)),
    add_node: (type, pos) => json(/* 端口模板 + mgr.addNode */),
    connect: (a, b) => mgr.addLink(mgr.createLinkByPorts(a, b)),
    save: () => mgr.saveCanvasDataToSrvNow(true),
    run_group: (gid) => mgr.runWorkflow('pidWorkflow', gid),
    run_node: (id, mode) => mgr.runWorkflow(mode, id),
    wait_status: (id, expect, sec) => { /* getAllRunningStatus */ },
  }
}
module.exports = { create }
```

只跑已有组、不要连续搭图时，可用 `node wf-cli.js`（同样先 login）。Manager 在 Node 里 stub 成本过高时的退路：直接调已有 `startWorkflow()`（无 `checkCanRun`、无内存里连续 addNode）。

## 5. 前端改什么

Jest 已能在 jsdom 里 `getInstance()` / `openWorkflow` / `addNode`（[`tests/workflow/init.ts`](../tests/workflow/init.ts)）。接到真环境卡的是浏览器/CS，不是算法。

**request：** 从 [`request.ts`](../src/utils/request/request.ts) 抽出 `createRequest({ baseURL, getToken })`。页面仍用浏览器 `TokenStorage`。Node 用内存存储，`getToken` 读登录结果，不要从环境变量注入 Bearer。

**登录：** 复用 `getPubKey` / `login` / `refreshToken` / `userLogout`。`rsaEncode` 要能在 Node 跑。不要依赖 `EncryptStorage` / `Local` 才能刷新。

**Manager：小改优先，禁止第二套 HeadlessManager。**

| 档 | 做法 | 何时 |
| --- | --- | --- |
| A | 不改 Manager；jsdom + CS 空实现 | 先做，对齐现有 spec |
| B | `closeClient`、`runCommand`、读 `#canvas`：无则跳过或可注入 | A 在 `open`/`run` 上失败 |
| C | 抽出无 UI 核心 | 只有 B 变成满屏 `if (window)` 时 |

仍 `getInstance()`。无 CS 的 CI 上 stub `runCommand`，不测本机求解器。

## 6. 现有 GUI 用例怎么接

来源 `workflow_tpl_report.xlsx`：**53** 个 tpl、约 **308** 个参数（冒烟 33 / 驱动 20）。

| 类型 | 怎么接 |
| --- | --- |
| 运行组/节点 | `run_group` / `run_node` + `wait_status` |
| 编辑配置 | `module/config`；tpl 控件名 → JSON 路径对照表 |
| 多体导入、新建项目 | 已有 REST，bridge 或 service 直接调 |
| 拖动、连线、删线、工具箱新建 | 同一会话 `add_node` / `connect` |
| 结果图表、本机路径 | 可暂留 GUI / CS |

测试要的说明是「场景 → bridge 哪一方法 → 字段从哪来」，不要按 URL 写 53 篇 Wiki。

| 层 | 内容 |
| --- | --- |
| 场景索引 | tpl 名 → `login` / `add_node` / …（组 `mode=pid`，`group_21`→`21`） |
| JSDoc | 写在 bridge 与现有 service 上 |
| 配置对照 | **按节点类型**；多个「编辑-*」常是同一个 PUT |

关键路径留一份 Network 黄金 JSON。后端 Wiki 有协议就链接，前端只写差异（登录头 uuid/mac/csrf 等）。

## 7. 工时（1 名前端为主）

| 内容 | 人日 | 谁 |
| --- | --- | --- |
| Node 内存鉴权 + `login`/`logout` + 自动 refresh | 5–8 | 前端 |
| jsdom harness + CS stub + 通 `open`/`run` | 5–12 | 前端 |
| `wf-bridge.js`（多次 addNode/connect，返回 JSON） | 3–6 | 前端 |
| 冒烟编辑 → moduleConfig 对照 | 6–10 | 前端 |
| Fixture / 驱动非连线对照 | 3–6 | 前端出表 |
| 测试改 tpl、薄 Python `require` | 6–10 | 测试 |
| **前端小计** | **22–42** | 对外 **约 6 周** |
| **含测试改写** | **28–52** | 两人并行约 **5～6 周** |

车辆不走这座桥，见车辆方案。

## 8. 给用户 / 不做 / 风险

给用户：贴脚本 → 等跑完 → 刷新。JSPyBridge 只给测试机。要改当前页 state，只能 WebChannel / 页内 JS。

**不做：** 平行 Client 或再抄 `/auth/*`；注入 Bearer 当主路径；浏览器嵌 pythonia；用 Playwright 冒充本方案；CI 测 CS `runCommand`；登录做验证码 / SSO / 双因子。

**风险：** Manager 与 UI 耦合（Spike 后锁 A/B/C）；一进程一桥，CI 要隔离；动态搭图要清 Fixture；登录桩（公钥/csrf/uuid/mac）和后端对不齐会卡在 signin。





qt相关

