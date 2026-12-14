<p align="center">
  <img src="assets/logo.svg" alt="swarm.L logo" width="120" height="120" />
</p>

<h1 align="center">swarm.L</h1>

<p align="center">
  <strong>面向 Google Antigravity 原生 Swarm 的长程项目多智能体全局总管扩展插件</strong>
</p>

<p align="center">
  <a href="https://github.com/Lnnnnnnl/swarm-l/releases"><img src="https://img.shields.io/github/v/release/Lnnnnnnl/swarm-l?color=brightgreen&label=release" alt="Latest Release" /></a>
  <a href="https://github.com/Lnnnnnnl/swarm-l/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/Google%20Antigravity-Plugin-F59E0B.svg" alt="Google Antigravity Plugin" />
  <a href="https://github.com/Lnnnnnnl/swarm-l/stargazers"><img src="https://img.shields.io/github/stars/Lnnnnnnl/swarm-l?style=social" alt="GitHub Stars" /></a>
</p>

<p align="center">
  <a href="./README.md">English</a> | <strong>简体中文</strong>
</p>

---

**swarm.L** 是 **Google Antigravity 原生 `/swarm`** 的非侵入式工程化治理扩展插件：它**完整保留原生 `/swarm` 的全部多智能体消息板协作能力**，并在此基础上叠加**拉起蜂群前交互式选择子代理模型与思考强度**、防静默降级锁定、策划方案进度冻结、成果物隔离、三文件跨窗口轻交接体系，以及**纯可选的 DeepSeek API 外部增强接口**（严格限定仅用于代码/图片终审与高并发重复性批量任务，不配置零影响）。

> 原生 `/swarm` 行为不受任何影响；需要长程阶段治理与跨窗口续跑时，输入 `/swarm-l` 即可激活。

---

## 为什么需要 swarm.L？（原生 `/swarm` vs `swarm.L`）

长周期多智能体项目最容易在几个地方失控：**上下文膨胀断档**、**子代理模型与思考深度不可控/中途被静默降级**、以及**新窗口反复重读/重验已完成阶段**。`swarm.L` 从协议层彻底解决这些痛点：

| 对比维度 | 原生 `/swarm` | `swarm.L`（`/swarm-l`） |
| :--- | :--- | :--- |
| **多智能体消息板协作** | 完整原生能力 | **100% 保留**（执行者、验收者、监控者、频道分流、工作区隔离） |
| **子智能体模型与思考强度** | 隐式默认，需每次手写 | **拉起蜂群前主动询问**：先查询真实可用模型列表，由你点选**子代理模型 + 思考强度**后全员显式锁定；配额不足立即停等汇报，绝不静默降级 |
| **策划方案与进度追踪** | 停留在对话内 | 沉淀 `.swarm_l/PLAN.md` + `.swarm_l/PROGRESS.md`，阶段通过即标 **`【已完成】`** 并冻结 |
| **跨上下文窗口交接** | 手动复述或翻长记录 | **三文件极简交接**（`PROGRESS.md`、`STYLE_CONTRACT.md`、`HANDOFF.md`）+ 3 行一键续跑指令 |
| **阶段交付物隔离** | 散落在对话与代码仓中 | 按阶段隔离存放至 `.swarm_l/artifacts/step_XX_<slug>/deliverables/` + ≤1 页 `MANIFEST.md` |
| **前序阶段读取策略** | 容易反复重跑与复验 | 已冻结阶段**免重读、免重验**；仅在联调/风格适配时按需只读成品（**Lazy Pull**） |
| **可选 DeepSeek API 接口** | 无 | **默认关闭、未配置零影响**：仅在**最终代码/图片验收审查**与**高并发高重复批量任务**提供可选项，其余任务一律不提供选项 |

---

## 核心增强能力（三大红线 + 可选 DeepSeek 增强接口）

### 1. 拉起蜂群前交互式选择「子代理模型 + 思考强度」并全员锁定
- **先查后问，绝不自作主张**：无论是新项目首次拉起蜂群，还是进入下一阶段/新窗口续跑准备拉起新蜂群，总管都会先调用 `swarm{action:"models", all:true}` 获取当前环境真实可用模型，再主动询问你要为子代理选择的 **模型** 与 **思考强度**（如 `XHigh` / `High` / `Medium` / `Low`；续跑时支持一键沿用上次配置，也支持按阶段或按角色灵活切换）。
- **全员显式锁定**：所有执行者（Author）、验收者（Verifier）、联调者（Integrator）、热修者（Hotfix）、防卡死监控者（Monitor）以及其派生的下级助手，全部显式锁定为你拍板的模型 ID。
- **配额耗尽绝不擅自降级**：若触发配额上限或容量不足，立即暂停受影响任务并向你汇报受影响成员与重置时间，等你决定继续等待还是显式切换其他模型。

### 2. 策划方案驱动 + `【已完成】` 进度冻结标注
- 立项时将《项目策划方案》原样沉淀为只读基准 `.swarm_l/PLAN.md`，并拆解为结构化全局进度表 `.swarm_l/PROGRESS.md`。
- 每通过验收一个阶段，直接在对应条目末尾标注 **`【已完成】`**、登记成品清单路径并立即**冻结锁仓**——后续子智能体与新窗口总管严禁重读历史过程或重复验收。
- 支持立项时自选两种验收拍板模式：
  - **模式 A（默认推荐 · 用户拍板）**：验收子 AI 检测通过 → 总管汇报精简摘要 → 用户确认通过 → 标 `【已完成】` 并锁仓进入下一阶段。
  - **模式 B（自动推进）**：验收子 AI 验证全部验收标准通过 → 总管直接标 `【已完成】`、锁仓并自动拉起下一阶段。

### 3. 跨窗口轻交接 + 成果物隔离 + 按需读取（Lazy Pull）
- **三文件极简换窗**：旧窗口上下文将满时，总管只更新 `PROGRESS.md`、`STYLE_CONTRACT.md`、`HANDOFF.md`。新窗口总管启动后**只读这 3 个文件**即可无缝续跑，彻底告别翻阅冗长历史聊天记录。
- **交付物纯净隔离**：每个阶段的最终成品存放在 `.swarm_l/artifacts/step_XX_<slug>/deliverables/`，配套 ≤1 页极简索引 `MANIFEST.md`（严禁混入过程聊天或调试日志）。
- **按需只读成品（Lazy Pull）**：后续阶段默认**零读取**前序目录；仅在实际联调或风格适配时按需查阅对应 `MANIFEST.md` 并只读调用现成成品。若发现上游阻塞性缺陷，通过 `@coordinator [upstream-defect]` 定向上报并由总管决策绕过或定向热修。

### 4. 可选外部接口：DeepSeek API 增强适配（`v1.2.2`，未配置零影响）
- **纯可选扩展**：不接入 DeepSeek API 也能 100% 正常使用 `swarm.L` 全部功能，无任何报错或额外干扰。
- **DeepSeek 模型先查后问 + 默认 `max` 思考强度 + 淘汰模型默认拦截（`v1.2.2`）**：在启用 DeepSeek 之前，总管必须先执行 `deepseek_bridge.py models` 获取账户实时可用模型列表，弹窗让你**显式选定具体要调用的 DeepSeek 模型**（置顶推荐主力模型 `deepseek-flash`，醒目标注 `deepseek-v4-pro` 等已淘汰模型）。桥接脚本强制要求每次显式传 `--model`（零静默默认），对 `verify-code` / `verify-image` / `batch` **默认显式发送 `"reasoning_effort": "max"`**（避免官方 API 默认落到 `high`，亦可按需传 `--reasoning-effort {max,high,low,none}`），并**默认拦截已淘汰模型**。
- **严格限定适用范围（其余任务一律不提供此选项）**：
  - ✅ **仅以下 2 类场景提供可选项**：
    1. **最终蜂群验收审查 — 仅限「代码」与「图片/UI 截图」**：静态代码/diff 漏洞与契约审查（`verify-code`）、UI 截图与视觉风格一致性审查（`verify-image`，默认调用支持多模态视觉的 `deepseek-flash`）。
    2. **高并发、高重复性批量任务**（`batch`）：大量彼此独立、规则统一的批处理任务（如批量多语言文案翻译、批量 JSON/配置清洗、批量标签提取、批量模板化数据生成等），支持并发控制、自动重试与 `--resume` 断点续跑。
  - ❌ **以下所有任务严禁提供 DeepSeek 选项**：3D 模型/物理碰撞/骨骼动作实测验收、音频/视频验收、浏览器/引擎实时交互验收、架构设计、核心功能研发、创意策划与复杂多文件联调。
- **零依赖 & 防泄露桥接工具**：内置 [scripts/deepseek_bridge.py](./skills/swarm-l/scripts/deepseek_bridge.py)（仅用 Python 3 标准库），严格从本机环境变量 `DEEPSEEK_API_KEY`（或仓库外 `~/.gemini/config/swarm-l.local.json`）读取密钥，**绝不打印、记录或提交任何 API 密钥**。详细说明见 [deepseek-optional-addon.md](./skills/swarm-l/references/deepseek-optional-addon.md)。

---

## 协作流架构

```mermaid
flowchart LR
    U["项目策划方案"] --> C1["旧窗口：Swarm.L 全局总管"]
    C1 -->|"先询问用户：子代理模型 + 思考强度"| W1["Step 01 执行者与验收者"]
    W1 -.->|"纯可选：仅限代码/图片终审 或 高并发重复批处理"| DS["可选 DeepSeek API 桥接"]
    W1 -->|"纯净成品 + MANIFEST.md"| A1[".swarm_l/artifacts/step_01/"]
    A1 -->|"验收通过并冻结 【已完成】"| H["三份轻交接文档：PROGRESS + STYLE_CONTRACT + HANDOFF"]
    H -->|"新窗口仅读这 3 个文件"| C2["新窗口：Swarm.L 全局总管"]
    C2 -->|"确认沿用或切换模型与思考强度"| W2["Step 02 执行者与验收者"]
    A1 -.->|"按需只读成品 (Lazy Pull)"| W2
```

---

## 典型适用场景

- **多阶段游戏与 3D 生产管线**（Godot / Unity / Blender）：第 1 步场景建模渲染 → 第 2 步角色动作注入 → 第 3 步 UI 制作，通过 `STYLE_CONTRACT.md` + Lazy Pull 保证全程美术风格高度统一且不爆上下文（第 3 步 UI 截图终审时还可选用 DeepSeek 辅助视觉复核）。
- **大型全栈应用研发**：数据库与接口契约 → 后端服务 → 前端交互 → 端到端联调，跨多个对话窗口推进而不出现架构漂移（代码终审或大批量 i18n 文案翻译时可选用 DeepSeek 加速）。
- **复杂工程重构与迁移**：按模块逐阶段冻结验收，避免后续智能体误改已通过测试的基线代码。

---

## 安装方式

### 方式一：Antigravity CLI 一键安装（推荐）

```bash
agy plugin install https://github.com/Lnnnnnnl/swarm-l
```

### 方式二：Git Clone 手动全局安装

- **macOS / Linux**：
  ```bash
  git clone https://github.com/Lnnnnnnl/swarm-l.git ~/.gemini/config/plugins/swarm-l
  ```
- **Windows (PowerShell)**：
  ```powershell
  git clone https://github.com/Lnnnnnnl/swarm-l.git "$env:USERPROFILE\.gemini\config\plugins\swarm-l"
  ```

### 方式三：项目/工作区级安装（团队共享）

直接克隆到你项目的 `.agents/plugins/` 目录下，提交到团队仓库后所有成员开箱即用：

```bash
git clone https://github.com/Lnnnnnnl/swarm-l.git .agents/plugins/swarm-l
```

### 可选配置：接入 DeepSeek API（不配置不影响使用）

仅通过本机环境变量配置 `DEEPSEEK_API_KEY`（**切勿写入任何 Git 仓库文件**）：

- **Windows (PowerShell)**：
  ```powershell
  [Environment]::SetEnvironmentVariable("DEEPSEEK_API_KEY", "<你的-DeepSeek-API-Key>", "User")
  ```
- **macOS / Linux**：
  ```bash
  export DEEPSEEK_API_KEY="<你的-DeepSeek-API-Key>"
  ```
- **安全检测连接状态**（绝不输出密钥明文）：
  ```bash
  python ~/.gemini/config/plugins/swarm-l/skills/swarm-l/scripts/deepseek_bridge.py status
  ```

### 验证安装

```bash
agy plugin validate ~/.gemini/config/plugins/swarm-l
agy plugin list
```

或在 Google Antigravity 的 **Customizations（自定义）** 面板中确认 **swarm.L**（`swarm-l`）已启用即可生效。

---

## 快速上手

1. **新项目立项启动**
   ```text
   /swarm-l 接管我的新项目（目录：<项目路径>），请按以下策划方案建立进度表并启动第一阶段：...
   ```
   总管会先查询可用模型并弹窗让你选择**子代理模型**、**思考强度**和**验收拍板模式**，再初始化 `.swarm_l/` 并按你的选择拉起第一阶段蜂群。

2. **旧窗口上下文将满时执行交接**
   ```text
   当前上下文快满了，请按 /swarm-l 规范整理进度表与交接单准备换窗口。
   ```
   总管会收口更新三份交接文件、静默监控者，并生成一段可直接复制的 3 行新窗口续跑指令。

3. **新窗口无缝续跑**
   ```text
   /swarm-l 请作为项目全局总管接手交接。
   项目根目录：<项目绝对路径>
   只需读取 .swarm_l/HANDOFF.md、.swarm_l/PROGRESS.md 和 .swarm_l/STYLE_CONTRACT.md，严格遵守已标【已完成】阶段免重读免重验原则，确认模型与思考强度后直接启动下一阶段。
   ```

---

## 项目内自动生成的交接目录结构

在由 `swarm.L` 接管的项目中，根目录会自动维护如下交接仓：

```text
<项目根目录>/.swarm_l/
├── PLAN.md                     # 原始项目策划方案（只读基准）
├── PROGRESS.md                 # 全局进度表（含用户选定的模型与思考强度）
├── HANDOFF.md                  # 跨窗口交接单（新窗口总管恢复的唯一入口）
├── STYLE_CONTRACT.md           # 风格与技术接口契约（保障跨阶段一致，<=2页）
└── artifacts/                  # 子 AI 交付物隔离仓
    ├── step_01_<阶段名>/
    │   ├── MANIFEST.md         # <=1 页极简成品索引（不含过程聊天记录）
    │   └── deliverables/       # 本阶段纯净成品资产
    └── step_02_<阶段名>/
        ├── MANIFEST.md
        └── deliverables/
```

---

## 插件仓库结构

```text
swarm-l/
├── plugin.json                                     # Antigravity 插件清单
├── README.md                                       # 英文说明文档
├── README.zh-CN.md                                 # 简体中文说明文档
├── CONTRIBUTING.md                                 # 贡献指南
├── LICENSE                                         # MIT 开源协议
├── assets/
│   └── logo.svg                                    # 插件图标
└── skills/
    └── swarm-l/
        ├── SKILL.md                                # Swarm.L 全局总管核心协议
        ├── scripts/
        │   └── deepseek_bridge.py                  # 可选 DeepSeek API 桥接 CLI（仅代码/图片终审与高并发重复批处理）
        ├── references/
        │   ├── deepseek-optional-addon.md          # 可选 DeepSeek 适用白名单、配置与防泄露指南
        │   ├── handoff-protocol.md                 # 交付隔离、Lazy Pull 与跨阶段缺陷上报细则
        │   └── worker-brief-templates.md           # 执行者 / 验收者 / 监控者及可选 DeepSeek Brief 模板
        └── resources/
            ├── HANDOFF.template.md                 # 跨窗口交接单模板
            ├── MANIFEST.template.md                # 阶段成品索引模板
            ├── PROGRESS.template.md                # 全局进度表模板
            └── STYLE_CONTRACT.template.md          # 风格与技术契约模板
```

---

## 常见问题（FAQ）与自定义

- **安装后会覆盖或影响原生 `/swarm` 吗？**
  完全不会。原生 `/swarm` 保持原有行为，仅在主动调用 `/swarm-l` 时启用本协议。
- **不配置 DeepSeek API 也能正常使用吗？**
  完全可以！DeepSeek 扩展接口是 100% 可选的，不配置 `DEEPSEEK_API_KEY` 不会产生任何报错或流程变化。
- **哪些环节才会出现 DeepSeek 可选项？**
  严格限制在两类场景：**（1）最终蜂群验收审查中的代码审查与图片/UI 截图审查；（2）高并发、高重复性的批量子任务**。其余一切任务（3D/物理/动作实测验收、音视频验收、架构设计、核心研发、创意策划等）一律不显示 DeepSeek 选项。
- **需要改配置文件才能换子代理模型或思考强度吗？**
  完全不需要！每次拉起蜂群前 `swarm.L` 会自动调用 `swarm{action:"models", all:true}` 并弹窗让你自由选择**子代理模型**与**思考强度**；跨阶段或换窗口时也支持一键沿用上次配置或重新切换。
- **可以给执行者和验收者分配不同的模型吗？**
  可以。在拉起蜂群的询问环节，只需在自定义选项中说明各角色期望的模型与思考强度，总管就会按角色分别显式锁定。

---

## 欢迎贡献

欢迎提交 Issue 或 Pull Request 交流长程多智能体协作经验，详情见 [CONTRIBUTING.md](./CONTRIBUTING.md)。

如果 **swarm.L** 帮你在大型项目中省下了大量上下文和返工成本，欢迎点一个 **Star** ⭐ 支持一下！

## 开源协议

本项目基于 [MIT License](./LICENSE) 开源。
