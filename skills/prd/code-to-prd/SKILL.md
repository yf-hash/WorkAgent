---
name: code-to-prd
description: >
  基于 Git 仓库（前端代码为主）逆向还原为结构化 PRD 中间产物（页面清单 / 字段 / 交互 / 接口 / 枚举 / 页面关系）。
  适用于：已有代码但缺 PRD、二期迭代前梳理现状、接手遗留系统、为后续 /prd-writer-general 提供事实底稿。
  本 skill 只做"事实提取"，不做"需求规范化"；规范化 PRD 由下游 prd-writer-general 完成。
  触发词：从代码生成 PRD、代码转文档、逆向还原需求、梳理页面逻辑、分析前端代码、给已有代码补 PRD、基于 Git 仓库写 PRD、code-to-prd。
user-invocable: false
effort: high
harness:
  execute:
    preset: writing-scoped
  constrain:
    profile: writing-safe
    gates: [before-write]
  loop:
    mode: one-shot
  memory:
    scope: project
    reads: [project-context]
  security:
    danger-level: low
upstream:
  source: https://github.com/lihanglogan/code-to-prd
  license: 见仓库 LICENSE
  original_skill: ./SKILL.upstream.md
---

# code-to-prd — 代码仓库 → PRD 事实底稿

> **职责边界**：本 skill 只负责"从代码里把事实抽出来"，产出**结构化中间产物**；
> **不负责**产出最终 PRD 的规范章节、五要素表、AC 用例表 — 那是 `prd-writer-general` 的职责。

## 一、何时使用本 skill

当且仅当以下条件**同时成立**：

1. 用户已有一个**可访问**的 Git 仓库（本地路径或可 clone 的 URL）
2. 用户希望产出 PRD，且愿意以"代码为准"作为事实底稿
3. 代码仓库以**前端代码为主**（React / Vue / Next.js / Nuxt / Svelte / Angular 等），或含明确的前端目录

不适用场景（请改路由）：

| 场景 | 推荐 |
|------|------|
| 用户只有一句话需求 → 无代码 | `/pm-clarify` → `/pm-solution` → `/pm-prototype` → `/prd` |
| 用户只有后端代码 | 走 `/pm-clarify` 人工澄清，本 skill 还原度低 |
| 用户只想做需求评审 / PRD 校验 | `/prd --validate` |
| 用户已有 PRD 想增量更新 | `/prd --mode update` |

## 二、调用约定

### 输入

```
repo: <本地路径 | Git URL>
output-dir: ./output/code-to-prd/{repo-name}-{yyyymmdd}/
locale: zh-CN（默认）
depth: full（默认，可选 quick：只出页面清单 + 模块概览）
```

### 产出（固定目录结构）

```
./output/code-to-prd/{repo-name}-{yyyymmdd}/
├── README.md                    # 系统总览（技术栈 / 路由 / 全局上下文）
├── pages/
│   ├── 01-{模块}-{页面名}.md    # 每页一文件，含 6 维度分析
│   ├── 02-...
│   └── ...
├── appendix/
│   ├── 枚举值字典.md             # 全局枚举 / 状态码汇总
│   ├── 页面关系图.md             # 页面跳转关系（Mermaid）
│   └── 接口清单.md              # 已接入 + 待开发接口汇总
└── manifest.json                # 元数据，供下游 prd-writer-general 读取
```

### `manifest.json` 契约（下游必读字段）

```json
{
  "source_repo": "<repo path or url>",
  "stack": { "framework": "react|vue|next|...", "router": "...", "state": "..." },
  "modules": [
    { "id": "M01", "name": "用户管理", "pages": ["01-用户管理-列表页.md", "02-用户管理-详情页.md"] }
  ],
  "pages_total": 14,
  "apis": { "implemented": 23, "to_be_developed": 7 },
  "enums": 12,
  "generated_at": "2026-12-03T10:00:00+08:00"
}
```

下游 `prd-writer-general` 依据 `manifest.json` + `pages/*.md` 产出最终 PRD。

## 三、工作流（三阶段）

### Stage 1：项目全局扫描（必做）

1. **识别技术栈**：读 `package.json` / `pom.xml` / `go.mod`；判断框架、路由方式、状态管理、i18n 方案
2. **梳理路由与页面清单**：
   - 集中式路由（Vue Router / React Router）→ 读路由配置
   - 文件系统路由（Next.js App Router / Nuxt / Remix）→ 从目录推断
   - 每页记录：路径、标题、所属模块、关联组件文件路径
3. **全局上下文**：鉴权体系、通用布局、全局枚举 / 常量、API base URL 与拦截器
4. **i18n 文件**：提取翻译 key → 中文映射，后续字段中文名的权威来源

**产出**：`README.md` + 初版 `manifest.json`

### Stage 2：逐页深度分析（核心）

对每一页按以下 6 维度分析，一页一文件：

| 维度 | 必写内容 |
|------|---------|
| A 页面概述 | 一句话定位 + 使用场景 + 在系统中的作用 |
| B 布局与区域 | 主要区域（搜索区 / 表格区 / 详情区 / 操作栏等）+ 位置关系 |
| C 字段清单 | 表单字段 / 表格列 / 操作按钮逐一列出，含类型、必填、默认值、校验、业务说明 |
| D 交互逻辑 | 按"操作 → 响应"组织：初始化 / 搜索筛选 / 新增编辑删除 / 分页排序 / 校验 / 状态流转 / 导入导出 / 联动 / 权限 |
| E 接口依赖 | 分**已接入**（真实 HTTP 调用）和**待开发**（mock / 硬编码 / setTimeout 模拟）两种表格 |
| F 页面关系 | 来源页 / 目标页 / 携带参数 / 数据联动 |

**字段中文名获取优先级**（关键）：
1. 代码中的中文硬编码文案
2. i18n 翻译 key 对应的中文值
3. `placeholder` / `label` 属性
4. 变量名合理翻译（最后手段，须标【基于代码推断】）

**接口判定线索**：
- `setTimeout` / `Promise.resolve()` 直接返回数据 → **待开发**
- 数据定义在组件内 or `mock.ts` / `__mocks__/` → **待开发**
- 真实 HTTP 调用（axios / fetch / httpGet）且路径确定 → **已接入**

### Stage 3：附录与 manifest 生成

1. **枚举值字典**：扫 `constants` / `enums` / `valueEnum` 配置，穷举所有状态码 → 中文含义映射
2. **页面关系图**：用 Mermaid flowchart 画出跳转关系，标注携带参数
3. **接口清单**：合并所有页的 E 维度，分"已接入"和"待开发"两张总表
4. **最终 `manifest.json`**：填齐全部字段，供下游使用

## 四、强制约束（红线）

1. **不臆造业务含义**：无法确定的字段 / 逻辑用 `[待确认：{看到了什么} + {为什么不确定}]` 标注
2. **不写技术实现细节**：禁止写"使用 useState 管理 loading"，写"点击搜索后按钮进入加载态"
3. **页面文件自包含**：每个 `pages/XX.md` 只看自己即可理解，引用其他页面用相对链接
4. **枚举必须穷举**：不写"等多种状态"，必须列全所有枚举值
5. **弹窗 / 抽屉作为触发页的一部分**，不单独成文件，但内容要完整
6. **大型项目分批输出**（>15 页）：先 README + 页面清单让用户确认，再分批每批 3–5 页

## 五、与下游 prd-writer-general 的对接约定

```
code-to-prd 产物                  →   prd-writer-general 映射
─────────────────────────────────────────────────────────────
README.md 技术栈 / 全局上下文      →   文档说明 §1 + 产品概述 §2
manifest.json modules[]            →   功能需求 §4 的模块骨架（M01-Mxx）
pages/XX.md A 页面概述             →   模块概述（六步第 1 步）
pages/XX.md B 布局 + C 字段        →   产品结构（六步第 3 步）
pages/XX.md D 交互逻辑             →   交互逻辑规则（六步第 4 步） + 需求五要素表（六步第 5 步）
pages/XX.md E 接口依赖             →   需求五要素表【输入 / 前置】
pages/XX.md F 页面关系             →   业务流程与状态图（六步第 2 步）
appendix/枚举值字典.md             →   附录 §6 字典枚举值
appendix/页面关系图.md             →   附录 §6 流程图
appendix/接口清单.md               →   附录 §6 API 摘要
```

下游读取 `manifest.json` + 遍历 `pages/`，按**七段骨架 + 模块六步 + 五要素 + AC 用例**规范化产出最终 PRD。

## 六、上游归属

本 skill 核心方法论改编自 [lihanglogan/code-to-prd](https://github.com/lihanglogan/code-to-prd)（MIT License）。
完整原始 skill 内容保留在同目录 `SKILL.upstream.md`，作为方法论对照。
WorkAgent 适配层仅做：

1. 增加 Harness frontmatter（execute / constrain / loop / memory / security）
2. 新增**产出契约**（`manifest.json`）以支持下游 `prd-writer-general` 自动消费
3. 新增**上下游对接映射表**（§五）
4. 收敛**产出目录结构**到 `./output/code-to-prd/{repo-name}-{date}/`

## 七、调用示例

```bash
# 典型：本地仓库
/code-to-prd ~/work/admin-portal

# Git URL
/code-to-prd https://github.com/org/repo

# 仅跑快速版（15 分钟出页面清单）
/code-to-prd ~/work/admin-portal --depth quick

# 指定输出目录
/code-to-prd ~/work/admin-portal --output ./prd-draft/
```

一般情况下**不单独调用本 skill**；推荐走 `/prd-from-code <repo>` 一键编排（见该命令）。
