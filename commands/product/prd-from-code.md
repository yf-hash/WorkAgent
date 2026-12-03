---
name: prd-from-code
description: 从 Git 仓库生成规范化 PRD 的一键命令（两阶段流水线）。先调用 code-to-prd 将代码仓库逆向还原为事实底稿（manifest.json + pages/*.md + appendix/），再调用 prd-writer-general 按"七段骨架 + 模块六步 + 五要素表 + AC 用例表"规范化产出最终 PRD。适用于：已有代码缺 PRD、二期迭代前梳理现状、接手遗留系统、给招投标 / 评审补齐正式需求文档。
argument-hint: "<repo 路径或 Git URL> [--depth quick|full] [--mode outline|feature|full] [--validate] [--output <dir>] [--lang zh|en]"
allowed-tools: [Read, Write, Edit, Bash, Glob, Grep, AskUserQuestion]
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
---

# /prd-from-code — 基于 Git 仓库的 PRD 一键生成

## 一句话

**代码仓库进、规范化 PRD 出**。两阶段流水线：`code-to-prd`（事实底稿）→ `prd-writer-general`（规范化 PRD）。

## 工作流

```
Git 仓库
   │
   ▼  Stage 1
┌─────────────────────────────────────────┐
│ skills/prd/code-to-prd                  │
│  · 扫技术栈、路由、i18n                  │
│  · 逐页 6 维度分析（概述/布局/字段/交互/ │
│    接口/页面关系）                        │
│  · 产出：pages/*.md + appendix/ +        │
│    manifest.json                         │
└─────────────────────────────────────────┘
   │
   ▼  用户卡点：事实底稿审阅（可驳回重跑）
┌─────────────────────────────────────────┐
│ skills/prd/prd-writer-general           │
│  · Step 0 消费 manifest.json + pages/   │
│  · 七段骨架：文档说明 → 产品概述 → 用户 │
│    角色 → 功能需求 → 非功能 → 附录 →    │
│    待确认                                │
│  · 模块六步：概述 → 流程状态 → 产品结构 │
│    → 交互逻辑 → 五要素表 → AC 用例表    │
│  · 需求五要素表 + AC 验收用例表         │
└─────────────────────────────────────────┘
   │
   ▼
最终 PRD（.md，可选粘贴到 docx）
```

## 用法

```bash
# 典型：本地仓库，生成 full 完整 PRD
/prd-from-code ~/work/admin-portal

# Git URL
/prd-from-code https://github.com/org/repo

# 快速版（底稿只到页面清单，PRD 走 outline 对齐稿）
/prd-from-code ~/work/admin-portal --depth quick --mode outline

# 底稿 + feature 单功能详版（配合小范围迭代）
/prd-from-code ~/work/admin-portal --mode feature --validate

# 已有底稿（跳过 Stage 1，直接走 Stage 2 规范化）
/prd-from-code ./output/code-to-prd/admin-portal-20261203/ --skip-stage1

# 生成 + 自动校验（四类：完整性 / 一致性 / 歧义 / 埋点）
/prd-from-code ~/work/admin-portal --validate
```

## 参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `<repo>` | 必填 | 本地路径 / Git URL / 已有底稿目录 |
| `--depth` | `full` | `quick`（15 分钟出页面清单） / `full`（完整 6 维度逐页分析） |
| `--mode` | `full` | 规范化 PRD 档位：`outline` / `feature` / `full`，映射到 prd-writer-general 的 1 页 / 单功能 / 多功能完整版 |
| `--validate` | 关 | 生成后自动跑 PRD 校验（完整性 / 一致性 / 歧义 / 埋点） |
| `--skip-stage1` | 关 | 当 `<repo>` 已是底稿目录（含 manifest.json）时跳过 code-to-prd 阶段 |
| `--stage1-only` | 关 | 只跑 Stage 1（出事实底稿），不出规范化 PRD |
| `--rerun-module <Mxx>` | 无 | 只重跑指定模块的底稿（Stage 1 局部返工） |
| `--output` | `./output/prd-from-code/{repo-name}-{yyyymmdd}/` | 输出根目录 |
| `--lang` | `zh` | 输出语言 |

## 执行步骤

### Stage 1：code-to-prd（事实底稿）

1. 加载 `skills/prd/code-to-prd/SKILL.md`
2. 校验仓库可访问（Git URL 则先 `git clone --depth 1` 到临时目录）
3. 按 code-to-prd §三 三阶段执行：全局扫描 → 逐页 6 维度 → 附录与 manifest
4. 产出到 `{output}/draft/`：

   ```
   {output}/draft/
   ├── README.md
   ├── pages/01-*.md ...
   ├── appendix/{枚举值字典,页面关系图,接口清单}.md
   └── manifest.json
   ```

### 用户卡点（Gate）

> 向用户展示 `README.md` + `manifest.json` 摘要（模块数 / 页面数 / 接口数 / 待确认项数），
> 等待确认或驳回重跑。驳回时允许指定"重跑某个模块 / 某几页"。

### Stage 2：prd-writer-general（规范化 PRD）

1. 加载 `skills/prd/prd-writer-general/SKILL.md`
2. **Step 0** 强制启用：消费 `{output}/draft/manifest.json` + `pages/*.md`
3. 按七段骨架 + 模块六步 + 五要素 + AC 用例生成最终 PRD
4. 执行红线自检（结构校验、编号连续性、五要素完整性、AC 用例覆盖度）
5. 如 `--validate`：额外跑四类校验（完整性 / 一致性 / 歧义 / 埋点），产出 `PRD-validate.md`

产出到 `{output}/`：

```
{output}/
├── draft/                    # Stage 1 事实底稿（可追溯）
│   ├── README.md
│   ├── pages/
│   ├── appendix/
│   └── manifest.json
├── PRD.md                    # Stage 2 最终规范化 PRD（主交付物）
├── PRD-validate.md           # （--validate 时）校验报告
└── CHANGELOG.md              # 变更记录初版
```

## 与 /prd 的边界

| 场景 | 用 |
|------|---|
| **用户有代码仓库，要从代码出 PRD** | **本命令 `/prd-from-code`** |
| 用户只有一句话需求 | `/pm-pipeline`（M2–M7 全流水线） |
| 用户只想写 PRD（无代码无澄清） | `/prd --mode <outline|feature|full>` |
| 已有 PRD 增量更新 | `/prd --mode update <PRD 路径> <变更描述>` |
| 只做 PRD 校验 | `/prd ./PRD.md --validate` |
| 只做代码逆向不出规范化 PRD | 直接加载 `skills/prd/code-to-prd/SKILL.md` |

## 与端到端流水线的接入

端到端 6 模块流水线（`/pm-pipeline`）默认从 M2 需求澄清起步，适用于**无代码**场景。
当用户带着仓库来、且明确"以代码为准反推 PRD"，走本命令，等价于把 M2–M4（澄清 / 方案 / 原型）替换为 Stage 1 code-to-prd。

```
原端到端：  M2 澄清 → M3 方案 → M4 原型 → M5 PRD → M6 技术规格 → M7 归档
本命令：   Stage 1 code-to-prd  ────────── → M5 PRD → M6 技术规格 → M7 归档
                                           ▲
                                 事实底稿替代澄清/方案/原型
```

生成 PRD 后可继续手动跑：

```bash
/pm-tech-spec {output}/PRD.md       # M6 技术规格书
/pm-archive {output}                # M7 归档
```

## 常见问题

**Q：仓库里没有前端代码，只有后端？**
A：本命令对后端代码还原度低（接口定义能抽，但页面 / 交互全缺）。建议走 `/pm-clarify` + 人工澄清。

**Q：仓库非常大，几十个页面？**
A：Stage 1 会按模块分批输出，每批 3–5 页。建议第一次用 `--depth quick` 过一遍，再决定是否全量展开。

**Q：代码里的字段中文名不全？**
A：code-to-prd 优先级为：中文硬编码 > i18n key 中文值 > placeholder/label > 变量名翻译（标注【基于代码推断】）。
   最终 PRD 中这类字段会归入"待确认事项"，等待 PM 确认。

**Q：想对 Stage 1 底稿做人工修改后再跑 Stage 2？**
A：直接编辑 `{output}/draft/pages/*.md` 和 `manifest.json`，然后：

```bash
/prd-from-code {output}/draft/ --skip-stage1 --mode full
```
