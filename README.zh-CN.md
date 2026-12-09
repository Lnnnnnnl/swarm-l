<p align="center">
  <img src="assets/logo.svg" alt="swarm.L logo" width="120" height="120" />
</p>

<h1 align="center">swarm.L</h1>

<p align="center">
  <strong>面向 Google Antigravity 原生 Swarm 的长程项目多智能体全局总管扩展插件</strong>
</p>

<p align="center">
  <a href="https://github.com/Lnnnnnnl/swarm-l/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/version-1.0.0-brightgreen.svg" alt="Version 1.0.0" />
  <img src="https://img.shields.io/badge/Antigravity-Plugin-F59E0B.svg" alt="Antigravity Plugin" />
</p>

<p align="center">
  <a href="./README.md">English</a> | <strong>简体中文</strong>
</p>

---

**swarm.L** 是 Google Antigravity 原生 `/swarm` 的非侵入式工程化治理扩展插件：它**完整保留原生 `/swarm` 的全部多智能体消息板协作能力**，并在此基础上叠加面向大型、多阶段、跨上下文窗口项目的全局总管协议（适用于游戏开发、全栈工程、3D 管线、交互式世界构建等长周期项目）。

> 原生 `/swarm` 行为不受任何影响；需要长程阶段治理与跨窗口续跑时，使用 `/swarm-l` 即可激活。

---

## 核心增强能力（三大红线）

### 1. 全员模型强制锁定（`gemini-4-neon-xhigh`）
- 总管拉起的**所有**子智能体——包括执行者（Author）、验收者（Verifier）、联调者（Integrator）、防卡死监控者（Monitor）以及任意子智能体派生的下级助手——统一显式锁定为 **`Gemini 4 Neon (XHigh)`**（`gemini-4-neon-xhigh`，思考强度极高）。
- **配额耗尽不擅自降级**：若触发配额上限或容量不足，立即暂停受影响任务并向用户汇报受影响成员与重置时间，绝不私自切到弱模型糊弄交付。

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

---

## 协作流架构

```mermaid
flowchart LR
    U["项目策划方案"] --> C1["旧窗口：Swarm.L 全局总管"]
    C1 -->|"锁定 gemini-4-neon-xhigh"| W1["Step 01 执行者与验收者"]
    W1 -->|"纯净成品 + MANIFEST.md"| A1[".swarm_l/artifacts/step_01/"]
    A1 -->|"验收通过并冻结 【已完成】"| H["三份轻交接文档：PROGRESS + STYLE_CONTRACT + HANDOFF"]
    H -->|"新窗口仅读这 3 个文件"| C2["新窗口：Swarm.L 全局总管"]
    C2 -->|"锁定 gemini-4-neon-xhigh"| W2["Step 02 执行者与验收者"]
    A1 -.->|"按需只读成品 (Lazy Pull)"| W2
```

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
   总管会自动初始化 `.swarm_l/`、向你确认验收拍板模式，并拉起锁定 `gemini-4-neon-xhigh` 的第一阶段执行者与验收者。

2. **旧窗口上下文将满时执行交接**
   ```text
   当前上下文快满了，请按 /swarm-l 规范整理进度表与交接单准备换窗口。
   ```
   总管会收口更新三份交接文件、静默监控者，并生成一段可直接复制的 3 行新窗口续跑指令。

3. **新窗口无缝续跑**
   ```text
   /swarm-l 请作为项目全局总管接手交接。
   项目根目录：<项目绝对路径>
   只需读取 .swarm_l/HANDOFF.md、.swarm_l/PROGRESS.md 和 .swarm_l/STYLE_CONTRACT.md，严格遵守已标【已完成】阶段免重读免重验原则，直接启动下一阶段。
   ```

---

## 项目内自动生成的交接目录结构

在由 `swarm.L` 接管的项目中，根目录会自动维护如下交接仓：

```text
<项目根目录>/.swarm_l/
├── PLAN.md                     # 原始项目策划方案（只读基准）
├── PROGRESS.md                 # 全局进度表（标注【已完成】/【进行中】/【待开始】）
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
├── LICENSE                                         # MIT 开源协议
├── assets/
│   └── logo.svg                                    # 插件图标
└── skills/
    └── swarm-l/
        ├── SKILL.md                                # Swarm.L 全局总管核心协议
        ├── references/
        │   ├── handoff-protocol.md                 # 交付隔离、Lazy Pull 与跨阶段缺陷上报细则
        │   └── worker-brief-templates.md           # 执行者 / 验收者 / 监控者标准 Brief 模板
        └── resources/
            ├── HANDOFF.template.md                 # 跨窗口交接单模板
            ├── MANIFEST.template.md                # 阶段成品索引模板
            ├── PROGRESS.template.md                # 全局进度表模板
            └── STYLE_CONTRACT.template.md          # 风格与技术契约模板
```

---

## 自定义调整

- **切换锁定模型**：如需把子智能体锁定为其他模型，只需将 [skills/swarm-l/SKILL.md](./skills/swarm-l/SKILL.md) 与 [skills/swarm-l/references/worker-brief-templates.md](./skills/swarm-l/references/worker-brief-templates.md) 中的 `gemini-4-neon-xhigh` 替换为 `swarm{action:"models"}` 支持的目标模型 ID 即可。

---

## 欢迎贡献

欢迎提交 Issue 或 Pull Request 交流长程多智能体协作经验、补充模板或英文版提示词变体！

## 开源协议

本项目基于 [MIT License](./LICENSE) 开源。
