# 按模板重做公差分析 PPT 导出

> 覆盖范围：公差分析在线报告的 PPT 下载页序、母版/表格样式、参数概要分页、关键曲线截图。  
> 主要代码：[`src/mgr/online-report/optimize/intervalAnalysis.ts`](../src/mgr/online-report/optimize/intervalAnalysis.ts)、[`src/mgr/online-report/optimize/intervalPptConfig.ts`](../src/mgr/online-report/optimize/intervalPptConfig.ts)、[`src/mgr/online-report/downloadOnlineReport.ts`](../src/mgr/online-report/downloadOnlineReport.ts)

---

## 现状与差距

当前 [`intervalAnalysis.ts`](../src/mgr/online-report/optimize/intervalAnalysis.ts) 的 `downloadReport` 原先只做了两件事：母版上写死标题「多体动力学公差分析报告」，再用通用 [`transportPPT`](../src/mgr/online-report/utils/transportPPT.ts) 把每个顶层 Chapter 摊成一页。

对照模板 `多体动力学公差分析报告.pptx`（画布 13.33×7.5，对应已有 `LAYOUT_WIDE`），主要不一致如下：

- 模板**封面独立一页**；内页标题是章节名（分析目的 / 模型概要 / 参数概要 / 关键曲线（n）），不是每页重复报告总标题。
- 通用转换**不处理** `SectionType.IntervalCurve`，关键曲线导出是空的。
- 模型概要模板是**左文右图**两段键值文本，不是 Descriptions 表。
- 公差表模板列是「公差名 / 引用参数 / 下界 / 上界 / 单位」（无「类型」）；表头深色 `#0F2E3D`、白字 13pt、边框 `#D4DEDC`、强调色 `#0E7C86`。
- 关键曲线**每页 3 张**，卡片约 `(0.55/4.8/9.05, 2.2, 3.95×3.9)`，图约 `(0.70/4.95/9.20, 2.8, 3.65×3.0)`。
- 现有 `addTable` 正文写死 `fontSize: 7`，无法直接做出模板表格观感。

[`transportPPT`](../src/mgr/online-report/utils/transportPPT.ts) 仍被 DOE / 灵敏度等共用，**不要改它的默认行为**。做法对齐机器人报告：专用 PPT 配置 + 改 `downloadReport`（见 [`robotConfig.ts`](../src/mgr/online-report/robot/robotConfig.ts)）。

```mermaid
flowchart LR
  content[ISection content]
  prepare[注入曲线 echarts option]
  config[intervalPptConfig 按页拼装]
  dl[DownloadOnlineReport LAYOUT_WIDE]
  content --> prepare --> config --> dl
```

## 页面结构（按模板复刻）

| 页 | 内容 | 关键坐标（英寸） |
|---|---|---|
| 封面 | 标题 52pt 微软雅黑加粗；下一行元信息 | 标题 `(0.85, 2.0, 11.5×1.1)`；元信息 `(0.94, 4.07, 4.44×1.01)` |
| 模型概要 | 页标题 + 两段左栏文本 + 右图 | 标题走内容区 `(0.67, 0.67)`；文本 `(1.14, 1.99)` / `(1.14, 4.51)`；图 `(6.67, 1.99, 5.52×3.71)` |
| 参数概要 | 见下方分页规则 | 紧凑页表1 `(0.67, 1.83, 10.72×2.37)`；表2 `(0.67, 4.54, 10.72×2.29)`；拆页时单表 `(0.67, 1.83)`，行高 0.34 |
| 文本章节 | 分析目的等可编辑 Input（当前无独立「结论」章） | `(1.14, 1.99, 6.98×3.22)` |
| 关键曲线 n | 每页最多 3 条；标题「关键曲线（n）」 | 见上 |

封面元信息：模板是 `{BU} {Group} {name} {date_and_time}`。工程里没有 BU/Group 字段，实现时填 **当前日期（及能取到的用户名）**，不保留花括号占位符。

模型图：接口 `modelSummary` 当前前端未映射截图。有 `image`/`imageUrl` 就插入，否则放浅灰矩形占位，不把模板里的示例 PNG 打进仓库。

## 实现要点

### 1. 新增 [`src/mgr/online-report/optimize/intervalPptConfig.ts`](../src/mgr/online-report/optimize/intervalPptConfig.ts)

导出 `buildIntervalPptConfig(content)`，返回 `IPptConfig`：

- **不要**在 slideMaster 里写死总标题；母版仅白底（或空）。每页自己写章节标题（18–24pt、微软雅黑、色 `#1C2A30`）。
- 封面 `isNeedMaster: false`。
- 模型概要用 `text` 拼「标签：值」换行（字段对齐模板：物体数量、运动副数量、驱动数量、柔性连接数量、力元数量 / 分析类型、仿真时间、仿真步数），从已有 `modelSummaryDesc` 的 items 取值。
- 参数表列按模板，**去掉公差表「类型」列**；表头/单元格样式通过下面第 3 点传入。
- 关键曲线用 `SlideType.MULTIPLE` + `transFormSingle`：按 `keyCurves.children` 每 3 个一页；每格：卡片 rect（浅底或细框）+ 曲线名 15pt + `type: 'chart'`，`path` 指向对应 `IntervalCurve` 的 `config`（与机器人曲线页相同）。

配色常量集中写在该文件：`0F2E3D` / `0E7C86` / `D4DEDC` / `1C2A30`。

### 2. 重写 `downloadReport`（仅公差报告）

在 [`intervalAnalysis.ts`](../src/mgr/online-report/optimize/intervalAnalysis.ts) 中：

1. 深拷贝 `content`，避免污染在线报告编辑态。
2. 对每个 `IntervalCurve`：用已有 [`getIntervalCurveSeriesData`](../src/mgr/post/intervalCurve.ts) 拉点列，按页面组件同样规则组 `reportLine` 的 echarts `option`，写入 `config.options = { option }`，供 [`addChart`](../src/mgr/online-report/downloadOnlineReport.ts) 截 PNG。
3. `this.pptConfig = buildIntervalPptConfig(cloned)`，`new DownloadOnlineReport(..., 'LAYOUT_WIDE')` → `init` → `writeFile`。
4. **不再调用** `transportPPT`。

曲线条数为 0 时不生成曲线页；失败的单条曲线跳过并打日志，不让整份 PPT 失败（与页面 Empty 行为类似）。

### 3. 小幅增强 `addTable`（默认行为不变）

[`downloadOnlineReport.ts`](../src/mgr/online-report/downloadOnlineReport.ts) 的 `addTable` 增加可选 `headerOptions` / `bodyOptions`（或从 `value.config` 读取），未传时仍为现在的 `fontSize: 7` + 灰边框，避免影响机器人/其它报告。公差表传入：字号 13、表头填充 `#0F2E3D`、表头字白、边框 `#D4DEDC`。

### 4. 不改动的部分

- 在线报告章节结构（`getSimulationData` / 页面展示）保持不变；PPT 只是另一种排版。
- 不改 `transportPPT`、不嵌入原始 pptx、不把示例 `image1.png` 入库。

## 验收

- 导出页序：封面 → 分析目的 → 模型概要 → 参数概要（可多页）→ 关键曲线分页。`FRONT_TEXT_CHAPTER_IDS`（当前只有 `problemDesc`）决定哪些文本章节紧跟封面。公差报告不导出「结论」页：`getSimulationData` 不生成 `conclAndRecomm`，PPT 配置显式跳过该 id；在线报告侧 [`reportManager.ts`](../src/mgr/report/reportManager.ts) 仍会滤掉历史已落库的结论壳。
- 宽屏 16:9（`LAYOUT_WIDE`），字体以微软雅黑为主。
- 曲线数量 1 / 3 / 4 时分别得到 1 / 1 / 2 页曲线页。
- DOE 等其它报告下载不受影响。

## 结论（落地）

代码按模板用 pptxgenjs 复刻样式，不嵌入原始 pptx。入口：[`intervalAnalysis.ts`](../src/mgr/online-report/optimize/intervalAnalysis.ts) 的 `downloadReport`；页面配置：[`intervalPptConfig.ts`](../src/mgr/online-report/optimize/intervalPptConfig.ts)；表格样式扩展：[`downloadOnlineReport.ts`](../src/mgr/online-report/downloadOnlineReport.ts) 的 `headerOptions` / `bodyOptions`（默认仍为 7pt，其它报告不变）。

相对初版方案的调整（对齐当时已重构的报告数据结构）：

- **封面**：大标题用下载传入的 `title`；元信息只填 `编制日期：YYYY.MM.DD`。没有 BU/Group；用户名只在 React store，管理器里不取。
- **模型概要**：右侧用 `modelPreview.config.src`（`joinImageBaseUrl` 后的项目 snapshot）；无图则浅灰矩形。`addImage` 支持 `data:` URL。
- **参数表列**：公差为「公差名 / 下界 / 上界」；结果请求为「结果请求 / 最小包络 / 最大包络」（不再用模板里的引用参数、单位、类型、内容）。
- **文本章节**：不生成、不导出「结论」。包络数值在结果请求表。`problemDesc`（分析目的）走 `FRONT_TEXT_CHAPTER_IDS`，紧跟封面。
- **曲线导出**：见下方「关键曲线为什么是图片」。

### 关键曲线为什么是图片（已确认）

PPT 里的曲线是 **echarts 离屏截图后以 PNG 贴进去的**，不是 pptxgenjs 原生图表。入口：[`downloadOnlineReport.ts`](../src/mgr/online-report/downloadOnlineReport.ts) 的 `addChart`：开一个离屏 `div` → `echarts.init` → `setOption` → `getDataURL({ type: 'png' })` → `slide.addImage`。公差报告在导出前由 [`intervalAnalysis.ts`](../src/mgr/online-report/optimize/intervalAnalysis.ts) 的 `prepareCurveCharts` 拉点列、用 `useChartEvents('reportLine')` 写成 `config.options`，供这条路径使用。

原因：pptxgenjs 的 `addChart` 只能生成 PPT 原生折线/柱/饼等，样式能力有限。报告曲线是 echarts 的 `reportLine`（上下包络双线、图例 `left: 66px / top: 14%`、轴名与 `nameGap`、平滑且隐藏数据点），原生图表无法对齐页面观感。做法与机器人报告一致：**截图保证 PPT 与页面一致**。

代价：PPT 里不能再编辑曲线数据；放大会有点糊。当前离屏画布约 `500 × (宽/高)` 乘 472 像素，贴进卡片图框 `3.65×3.0` 英寸，约 160 dpi。评估过 `pixelRatio: 2~3` 提清晰度和改成原生折线图两条路，**保持截图、不改清晰度**。

注意：在 Node 环境（无 DOM / canvas）跑导出时 `echarts.init` 无法执行，曲线页只会留下卡片框；浏览器里点下载才会真正截出图。mock 数据（[`intervalMockContent.ts`](../src/mgr/online-report/optimize/intervalMockContent.ts)）已自带 `options.option`，但仍依赖浏览器里的 `addChart` 截图。

### 参数概要分页（已确认）

常量：`PARAM_ROWS_PER_PAGE = 12`（每页数据条数上限，不含表头）。

`packParamBlocks` 把「公差表 → 结果请求表」当成一串数据行按每页 12 条装箱：一页没装满就接着放下一张表，装满才翻页，表被切断时下一页继续。

- 6 + 5 = 11：一页，上下双表，标题「参数概要」（不加序号）。
- 15 + 4：第 1 页公差 12 条；第 2 页公差剩余 3 条 + 结果请求 4 条，共 2 页，标题「参数概要（1）」「参数概要（2）」。
- 两表皆空：不生成参数概要页。
- 每张表高 `(行数 + 1) × 0.34` 英寸，页内自 y=1.83 依次向下堆叠，表间隙 `0.34`。最坏情况（一页 12 条数据 + 2 个表头 + 间隙）约 5.10 英寸，底部约 6.93，不越过 7.5 英寸画布。

### 文本页分页（已确认）

分析目的这类「章节标题 + Input 文本」的页面会分页。公差报告没有结论章。

常量：`TEXT_LINES_PER_PAGE = 12`，`TEXT_LINE_H = 0.38`。

- 按 `\n` 切分文本，每页 12 行；多页时标题「分析目的（1）」「分析目的（2）」…，单页不加序号。
- 文本框沿用模板的 `(1.14, 1.99, 6.98×3.22)`，行数多时高度取 `行数 × 0.38`（12 行约 4.56 英寸），底部约 6.55，不越过画布。WPS 不执行 `fit: 'shrink'`，靠分页而非缩字保证不溢出。

### mock 验证

用 node 环境（`testEnvironment: 'node'`）直接跑 `buildIntervalPptConfig` + `DownloadOnlineReport`，`ppt.writeFile` 落盘后用 WPS COM（`KWPP.Application`）逐页导 PNG 核对版式。曲线页在 node 下没有 DOM，`addChart` 会跳过截图，只能校验卡片与标题位置。
