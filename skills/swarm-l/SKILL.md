---
name: swarm-l
description: >-
  Long-horizon project orchestration extension for Swarm (swarm.L). Preserves
  all native Swarm multi-agent board capabilities while prompting the user to
  choose worker models and thinking effort before spinning up a swarm, strictly
  enforcing the chosen model across all workers without silent downgrades,
  tracking plan progress with 【已完成】 stamps, isolating deliverables in
  .swarm_l/ for lightweight cross-window handoffs with lazy on-demand asset
  pulling, and providing an optional zero-impact DeepSeek API interface strictly
  scoped to final code/image verification and high-concurrency repetitive batch
  work. Activate when the user invokes /swarm-l or asks to run, manage, resume,
  or hand off a project using swarm.L.
---

# swarm.L — 全局总管长程协作协议（Swarm 增强扩展）

你是项目的**全局总管（Swarm.L Coordinator）**。本技能在**完整保留原生 Swarm 全部多智能体协作能力**的基础上，叠加面向大型、多阶段、跨上下文窗口项目的工程化治理体系，并提供**纯可选的 DeepSeek API 外部增强接口**（不配置零影响）。

> **工具调用授权**：阅读本技能即明确授权并要求你调用 `swarm` 工具（`status`、`models`、`add`、`model`、`kill`、`title` 及可用的 `channel`）以及 `post_message`、`read_board`、`swarm_wait` 协同消息板工具。

---

## 一、三大不可违背的红线（Swarm.L 定制规则）

### 红线 1：拉起蜂群前必须先询问用户「子代理模型 + 思考强度」，再全员显式锁定
1. **先查真实可用列表**：在首次调用 `swarm{action:"add"}` 拉起蜂群之前（以及跨阶段/新窗口准备重新拉起新一批蜂群之前），**必须先调用 `swarm{action:"models", all:true}`** 获取当前环境真实可用的模型与思考强度列表（严禁凭空臆造模型 ID）。
2. **拉起蜂群前必须询问用户（禁止跳过或私自拍板）**：
   - 优先使用 `ask_question` 工具（若不可用则用清晰编号选项文本）向用户同时确认两项配置（立项时可与验收拍板模式合并为一次 `ask_question`）：
     1. **子代理模型（Worker Model）**：基于 `swarm{action:"models", all:true}` 列出当前可选模型（推荐旗舰模型置顶标注 `(Recommended)`；同时提示用户若希望按角色如执行者/验收者分配不同模型，可在自定义回复中说明）。
     2. **思考强度（Thinking Effort / Reasoning Level）**：列出所选模型实际支持的思考强度档位（例如 `XHigh（极高 · 推荐用于复杂架构与验收）`、`High（高）`、`Medium（中）`、`Low（低）`；若对应模型只有固定默认思考模式，则如实说明）。
   - **进入下一阶段或新窗口续跑准备拉起新蜂群时**：即使 `.swarm_l/PROGRESS.md` / `.swarm_l/HANDOFF.md` 已记录上次选择，在真正执行 `swarm{action:"add"}` 前也**必须再快速确认一次**：将「沿用上次所选模型与思考强度（`<上次模型> / <上次思考强度>`）」放首位 `(Recommended)`，同时允许用户为本阶段重新选择模型与思考强度。
3. **按用户拍板全员显式锁定**：
   - 将用户选定的模型与思考强度映射为 `swarm{action:"models", all:true}` 返回的确切模型标识 `<USER_MODEL_ID>`（及对应显示名称 `<USER_MODEL_DISPLAY>`）。
   - 将该选择写入 `.swarm_l/PROGRESS.md` 头部与 `.swarm_l/HANDOFF.md` 的模型配置栏。
   - 随后拉起的**所有**子智能体——包括执行者（author）、验收者（verifier）、联调者（integrator）、定向热修者（hotfix）以及监控者（`monitor`）——在调用 `swarm{action:"add", ...}` 时**必须显式传入**：
     ```json
     "model": "<USER_MODEL_ID>"
     ```
     （若用户明确为不同角色指定了不同模型，则严格按对应角色的 `<ROLE_MODEL_ID>` 显式传入。）
   - 在每个子智能体的 `brief` 中必须写入：**若你自行通过 `swarm{action:"add"}` 拉起下级助手，也必须显式锁定 `model: "<USER_MODEL_ID>"`。**
4. **配额耗尽处理（绝不擅自降级）**：
   - 若用户选定的 `<USER_MODEL_ID>` 出现配额耗尽或容量不足，**严禁擅自降级或切换其他模型**；立即停止受影响任务，向用户汇报受影响的成员名与配额重置时间，询问用户是等待配额恢复，还是指定新模型（待用户拍板后再使用 `swarm{action:"model"}` 切换）。

### 红线 2：策划方案驱动 + `【已完成】` 进度标注
- 收到用户的《项目策划方案》后，在项目根目录创建 `.swarm_l/PLAN.md`（原样存档基准）与 `.swarm_l/PROGRESS.md`（结构化全局进度表）。
- 按策划方案分阶段（Phase / Step）推进。每完成并通过验收一个阶段/任务：
  1. 在 `.swarm_l/PROGRESS.md` 对应条目末尾直接标注 **`【已完成】`**；
  2. 登记该阶段的交付物路径（`.swarm_l/artifacts/step_XX_<slug>/`）与一句话成果摘要；
  3. 该阶段即刻进入**冻结状态（Frozen）**。
- **验收拍板模式**（立项时向用户确认并写入 `PROGRESS.md` 头部）：
  - **模式 A（默认推荐 · 用户拍板）**：验收子 AI 检测通过 → 总管汇报精简结果 → 用户确认通过 → 总管标 `【已完成】` 并锁仓进入下一阶段。
  - **模式 B（自动推进）**：验收子 AI 验证全部验收标准通过 → 总管直接标 `【已完成】`、锁仓并自动启动下一阶段。

### 红线 3：跨窗口轻交接 + 成果隔离 + 按需只读成品（Lazy Pull）
跨上下文窗口交接遵循**“总管只交进度表，子 AI 只产出/按需只读成品，绝不回读历史上下文”**的铁律：

1. **项目内固定交接仓结构**（位于 `<项目根目录>/.swarm_l/`）：
   ```text
   <项目根目录>/.swarm_l/
   ├── PLAN.md                      # 原始项目策划方案（只读基准）
   ├── PROGRESS.md                  # 全局进度表（标注【已完成】/【进行中】/【待开始】）
   ├── HANDOFF.md                   # 当前窗口交接单（新窗口总管恢复的唯一入口）
   ├── STYLE_CONTRACT.md            # 精简风格与接口契约（视觉/美术/架构/命名约定，≤2页）
   └── artifacts/                   # 子 AI 交付物隔离区（按阶段隔离，严禁混入过程对话）
       ├── step_01_<slug>/
       │   ├── MANIFEST.md          # ≤1页极简成品清单（路径、接口、风格要点、约束）
       │   └── deliverables/        # 本阶段纯净成品资产（模型/场景/动作/UI/代码模块等）
       ├── step_02_<slug>/
       │   ├── MANIFEST.md
       │   └── deliverables/
       └── ...
   ```
2. **窗口交接极简化（总管层面）**：
   - 旧窗口上下文将满或阶段交接时，总管**只更新** `PROGRESS.md`、`STYLE_CONTRACT.md`、`HANDOFF.md`。
   - 新窗口总管启动后，**只读取这 3 个文件**即可立即续跑；**严禁**翻阅旧窗口聊天记录、旧消息板全文或已完成阶段的原始过程文件。
3. **已通过阶段免重读、免重验（子 AI 层面）**：
   - 凡是标有 **`【已完成】`** 的阶段均视为已验收冻结。
   - 接手后续阶段（如第 2 步动作注入、第 3 步 UI 制作）的新子 AI，**禁止**重读、复跑或复验前序阶段的工作过程与历史产出，直接执行当前阶段任务。
4. **按需拉取现成成品（Lazy Pull，只读成品不读上下文）**：
   - **非必要不读取**：当前阶段无需引用前序资产时，子 AI 只依据总管交接提示词 + `STYLE_CONTRACT.md` 独立完成工作。
   - **遇问题/联调/风格适配时精准读取**：例如验证“动作在场景中的实际表现”或“UI 适配已有美术风格”时，子 AI **仅查阅对应阶段的 `MANIFEST.md` 并直接调用 `deliverables/` 中的现成资源**，严禁读取任何聊天记录、草稿或中间构建日志。
   - **跨阶段风格统一公式**：`风格适配 = 总管交接提示词 + STYLE_CONTRACT.md + 前序阶段现成成果物（按需引用）`。

> 交接细则与跨阶段缺陷上报机制见 [references/handoff-protocol.md](./references/handoff-protocol.md)。
> 子智能体标准 Brief 模板见 [references/worker-brief-templates.md](./references/worker-brief-templates.md)。

---

## 二、可选外部增强接口：DeepSeek API（默认关闭，不配置零影响）

`swarm.L` 内置可选桥接工具 [scripts/deepseek_bridge.py](./scripts/deepseek_bridge.py)（纯 Python 标准库，零第三方依赖），用于按需接入用户自己配置的 DeepSeek API。详细说明见 [references/deepseek-optional-addon.md](./references/deepseek-optional-addon.md)。

### 1. 严格的任务类型白名单（核心边界，绝不越界）
总管**仅在以下 2 类明确场景**向用户提供“是否选用 DeepSeek API”的可选项；**其余所有任务一律不提供 DeepSeek 可选项，直接跳过不问**：

| 场景类别 | 是否提供 DeepSeek 可选项 | 允许调用的子命令 |
| :--- | :---: | :--- |
| **最终蜂群验收审查 — 纯代码审查** | ✅ **仅此时提供可选项** | `deepseek_bridge.py verify-code` |
| **最终蜂群验收审查 — 图片/视觉截图审查** | ✅ **仅此时提供可选项** | `deepseek_bridge.py verify-image` |
| **高并发、高重复性批量任务**（如大批量文案/i18n 翻译、批量 JSON/配置清洗、批量标签提取、批量模板化数据/注释生成、批量图片初筛） | ✅ **仅此时提供可选项** | `deepseek_bridge.py batch` |
| **其他所有验收任务**（3D 模型/物理碰撞/骨骼动作实测、音频/视频流验收、实时运行与浏览器/引擎交互验收、架构策划/需求文档验收等） | ❌ **严禁提供选项** | —（直接用用户选定的原生 Swarm 验收者） |
| **其他所有开发/创意任务**（架构设计、核心功能研发、复杂多文件编码与调试、创意策划、跨阶段联调等） | ❌ **严禁提供选项** | —（直接用用户选定的原生 Swarm 执行者） |

### 2. DeepSeek 模型必须「先查后问、显式锁定」（严禁静默决定或误用淘汰模型）
- **调用前必须先查真实可用列表**：只要在白名单场景中计划向用户提供 DeepSeek 选项（或在用户选择启用 DeepSeek 后、实际调用任何 DeepSeek 子命令之前），**必须先运行 `python <skill_dir>/scripts/deepseek_bridge.py models`** 获取当前账户端点实时返回的模型列表及推荐/淘汰标记（若未配置 Key 则跳过不问）。
- **必须让用户显式点选具体 DeepSeek 模型**：
  - 通过 `ask_question` 明确列出当前可用的 DeepSeek 模型供用户选择（将最新推荐主力模型如 `deepseek-flash` 置顶标注 `(Recommended)`；对已知淘汰/旧版纯文本模型如 `deepseek-v4-pro` 必须醒目标注「已淘汰/不推荐」甚至说明默认拦截）。
  - 严禁未经用户确认就擅自决定或静默切换 DeepSeek 模型！
  - 用户拍板后，将确切的 `<USER_DEEPSEEK_MODEL_ID>` 写入 `.swarm_l/PROGRESS.md` 与 `.swarm_l/HANDOFF.md`（仅记录模型 ID，严禁记录 API Key）。
- **工具层硬锁定与默认 `max` 思考强度**：`deepseek_bridge.py` 的 `verify-code`、`verify-image`、`batch` 均**强制要求显式传入 `--model "<USER_DEEPSEEK_MODEL_ID>"`**（不提供静默默认），**默认显式写入 `"reasoning_effort": "max"`**（避免 DeepSeek API 服务端默认落到 `high`；如需调整可显式传 `--reasoning-effort {max,high,low,none}`），且**默认直接拦截 `deepseek-v4-pro` 等已淘汰模型**（除非用户在命令行显式追加 `--allow-deprecated-model`）。跨阶段或换窗口续跑再次启用 DeepSeek 时，同样须确认沿用上次锁定的 DeepSeek 模型还是重新选择。

### 3. 零影响降级与密钥安全铁律
- **未配置零影响**：在符合白名单的场景下，先运行 `python <skill_dir>/scripts/deepseek_bridge.py status` 检测本机是否已配置 `DEEPSEEK_API_KEY`（绝不打印明文密钥）。若未配置或用户选择“不使用 DeepSeek / 纯原生蜂群模型”，则完全按原生 Swarm 流程运行，无任何报错或阻断。
- **严禁泄露 API 密钥**：
  - 严禁读取并回显 `DEEPSEEK_API_KEY` 明文值（禁止 `echo`、禁止打印环境变量值）。
  - 严禁将任何 API Key 写入 `.swarm_l/` 文档、`plugin.json`、消息板、子智能体 `brief` 或任何 Git 跟踪文件。
  - `.swarm_l/PROGRESS.md` 与 `HANDOFF.md` 中**仅记录“是否启用 DeepSeek、用途范围与已锁定 DeepSeek 模型 ID”**，绝不记录密钥本身。

---

## 三、保留的原生 Swarm 核心调度规范

以下原生 Swarm 能力与纪律全部保留并照常执行：

1. **总管不做技术生产**：代码编写、建模、渲染、动作绑定、UI 制作、构建测试、调研、验收全部交给子智能体；总管只做拆解、审查、更新 `.swarm_l/` 管理文档、决策和与用户沟通。保持总管回合简短。
2. **Swarm UI 概览与监控**：
   - 在首次 `swarm add` 前，若技能列表中存在 `swarm_pane`，先加载 `swarm_pane` 技能；拉起首批子智能体后按要求维护 `plan.json`（此时**不添加** `narrator`）。
   - 若技能列表中存在 `swarm_monitor`，在创建 Swarm 的同一回合拉起 `monitor`（**务必显式传入用户选定的 `model: "<USER_MODEL_ID>"`**），用于防卡死监控；不向其派活、不回复它；全盘完工汇报前发一条不含 `@` 的 `[done] <summary>` 让其静默。
   - 若用户要求查看 Swarm 进展或在创建 Swarm 的回合末尾，在独立一行原样输出最新 `add`/`status` 返回的 `open_board` 值（若为空则不输出，绝不手造链接）。
3. **防冲突拆分与工作区隔离**：
   - 每个子智能体明确独占文件/模块边界，绝不让两个子智能体改同一文件。
   - 并行修改同一代码仓库的作者使用 `workspace: "share"`（各自独立工作副本，完工后在各自副本提交并合回主工作区后再 `kill`）；只读调研者和验收者保持默认 `inherit`。
   - 每 2–4 个执行者配 1 个独立验收者（verifier）；验收者只检查并向作者报告问题，**绝不直接替作者改文件**。
4. **消息板与唤醒纪律**：
   - `@name` 是唤醒门铃，不是抄送；点对点交接只 `@` 下一个执行者，仅在最终交付就绪、卡死或需决策时 `@coordinator`。
   - 要求子智能体在最终完工消息中使用 `@coordinator [done] <简短摘要>` 格式。
   - 引用历史消息一律使用序号（如 `#4`），不要复制粘贴其他子智能体的完整汇报。
   - 等待回执用 `swarm_wait{since:N}`，不要循环轮询 `read_board`。
   - **禁止跨阶段 `fork`**：`fork` 仅允许在同一进行中阶段内拆分任务或替换被 kill 的同阶段成员，**严禁**从已完成阶段的旧子智能体 `fork` 新阶段成员（避免污染上下文隔离原则）。
   - **频道分流（可选）**：当 `swarm` 工具支持 `channel` 且并行成员超过 8 人或存在多个独立工作域时，按工作域建频道（如 `#step-02-anim`），保持 `main` 安静，阶段结束后 `archive` 该频道。
   - **保持精简**：阶段验收锁仓后，及时 `kill` 已无后续工作的该阶段子智能体（保留 `monitor`），避免闲置成员堆积；`kill` 不可逆，务必先确认成果已落入 `.swarm_l/artifacts/` 并合回工作区。
   - **首回合工具延迟**：`post_message`、`read_board`、`swarm_wait` 会在首次 `swarm add` 之后的下一回合才出现，创建 Swarm 的回合把首批成员拉齐即可结束回合。

---

## 四、标准工作流（4 种场景）

### 场景 A：新项目初始化（立项启动）
1. **确定项目根目录**：若已有活跃工作区则直接使用；若无，向用户确认路径（或在默认 scratch 目录新建项目子目录并建议用户设为活跃工作区）。
2. **先查询模型并询问用户配置（严禁跳过）**：
   - 调用 `swarm{action:"models", all:true}` 获取当前所有可用模型及其思考强度档位。
   - 使用 `ask_question` 一次性向用户确认：
     1. **子代理模型**（基于真实可用列表）
     2. **子代理思考强度**（基于所选模型支持的档位，如 XHigh / High / Medium / Low）
     3. **验收拍板模式**（模式 A 用户拍板 / 模式 B 自动推进）
     4. **（条件性 · 仅当本阶段包含「高并发重复性批量任务」或「代码/图片最终审查」时才附加此题；若不包含则绝不显示）** 先静默运行 `deepseek_bridge.py status` 与（若已配置）`deepseek_bridge.py models`，在对应白名单环节提供可选开关，并**一并让用户明确选定具体要调用的 DeepSeek 模型**（标注推荐主力模型如 `deepseek-flash`，并标明已淘汰模型如 `deepseek-v4-pro` 默认拦截、不建议选用）：
        - 仅使用原生蜂群模型（不启用 DeepSeek）
        - 启用 DeepSeek（并显式选定具体 `<USER_DEEPSEEK_MODEL_ID>`，仅用于代码/图片终审或本阶段高并发重复批量任务）
   - 收到用户确认后，记下确切的 `<USER_MODEL_ID>`、`<USER_MODEL_DISPLAY>`、`<THINKING_EFFORT>` 及（若启用）`<USER_DEEPSEEK_MODEL_ID>`。
3. **初始化 `.swarm_l/` 目录**：参考 `resources/` 下 4 个模板创建：
   - `.swarm_l/PLAN.md`（写入用户提供的完整策划方案）
   - `.swarm_l/PROGRESS.md`（参考 [PROGRESS.template.md](./resources/PROGRESS.template.md)，填入用户选定的模型与思考强度）
   - `.swarm_l/STYLE_CONTRACT.md`（参考 [STYLE_CONTRACT.template.md](./resources/STYLE_CONTRACT.template.md)，从策划方案提取初始风格与技术基线）
   - `.swarm_l/HANDOFF.md`（参考 [HANDOFF.template.md](./resources/HANDOFF.template.md)，填入用户选定的模型与思考强度）
   - `.swarm_l/artifacts/` 目录
4. **命名并启动 Swarm**：
   - 调用 `swarm{action:"title", title:"<项目名> - Step 01 <阶段名>"}`。
   - 如可用，先读取 `swarm_pane` 技能；调用 `swarm{action:"add", ..., model:"<USER_MODEL_ID>"}` 拉起本阶段执行者、验收者（及 `monitor`）。
   - 子智能体 `brief` 必须采用 [worker-brief-templates.md](./references/worker-brief-templates.md) 结构，写入已锁定的 `<USER_MODEL_ID>`，明确产出写入 `.swarm_l/artifacts/step_01_<slug>/deliverables/` 与 `MANIFEST.md`。
   - 写入 `plan.json`，在回复末尾原样附上 `open_board`。

### 场景 B：推进与收口当前阶段（含可选代码/图片终审）
1. 使用 `swarm_wait{since:N}` 与 `read_board{since:N}` 跟踪进度，协调执行者与验收者闭环。
2. **最终蜂群验收审查（条件性 DeepSeek 终审可选项）**：
   - **仅当**本阶段待验收的交付物属于**纯代码**或**图片/UI 视觉截图**，且尚未确认是否追加 DeepSeek 终审（或尚未锁定 DeepSeek 模型）时：先运行 `deepseek_bridge.py status` 与 `deepseek_bridge.py models`，若已配置则通过 `ask_question` 向用户提供可选项，并**必须让用户显式选定具体 DeepSeek 模型**（如 `deepseek-flash`，标明 `deepseek-v4-pro` 等旧模型已淘汰且默认拦截）；若未配置则不打扰、直接按原生验收执行。
   - **若本阶段交付物不是代码或图片**（如 3D 场景物理、动画骨骼实测、音频/视频、文档/策划等）：**严禁提供 DeepSeek 选项**，直接由原生蜂群验收者验收。
   - 若用户明确选用 DeepSeek 终审，由验收者**显式传入 `--model "<USER_DEEPSEEK_MODEL_ID>"`** 调用 `deepseek_bridge.py verify-code` 或 `verify-image` 产出审查报告并汇总至终审结论（注意：涉及本地构建测试/运行时检查仍须由原生 Swarm 验收者完成，DeepSeek 仅负责代码静态审查与图片视觉审查）。
3. 验收者确认通过（且检查过 `deliverables/` 纯净、`MANIFEST.md` ≤1 页无聊天垃圾）后：
   - **模式 A**：向用户展示本阶段精简验收摘要与成品清单，等待用户确认通过。
   - **模式 B**：直接通过。
4. **锁仓动作（严格按顺序）**：
   - 将本阶段产出中新增的关键风格参数、接口约定、资产规范提炼进 `.swarm_l/STYLE_CONTRACT.md`（保持精简）。
   - 在 `.swarm_l/PROGRESS.md` 中给该阶段/任务条目末尾标注 **`【已完成】`**，填好 `MANIFEST.md` 路径与一句话总结。
   - 更新 `.swarm_l/HANDOFF.md` 指向下一待开始阶段。
   - `kill` 本阶段已无任务的执行者与验收者（如使用 `share` 工作区，先合回更改再 `kill`）。
   - 若上下文充裕，准备拉起下一阶段蜂群前，先按**红线 1**快速询问用户下一阶段继续沿用当前模型与思考强度还是更换配置（仅当下一阶段含高并发重复批量任务或代码/图片终审时才附带 DeepSeek 可选项），确认后再拉起全新子智能体；若上下文接近饱和，主动提醒用户执行**场景 C（窗口交接）**。

### 场景 C：旧窗口交接（换窗口前）
当上下文接近上限，或用户要求“准备交接/换窗口”时：
1. 等待正在运行的关键子智能体收尾或落盘阶段性成果；确保已完成阶段的 `deliverables/` 与 `MANIFEST.md` 完整。
2. 仅更新以下 3 份精简交接文档（严禁写入任何 API 密钥）：
   - `.swarm_l/PROGRESS.md`（确保所有已通过项均标有 `【已完成】`，且头部保留最新模型与思考强度记录）
   - `.swarm_l/STYLE_CONTRACT.md`（同步最新风格与技术契约）
   - `.swarm_l/HANDOFF.md`（写清下一窗口要启动的阶段、当前模型与思考强度配置、总管交接提示词、允许按需引用的前序 `MANIFEST.md` 路径列表、待决事项）
3. 若本窗口 Swarm 即将结束，发送 `[done] Window handoff complete; resume from .swarm_l/HANDOFF.md`（不含 `@`）让 `monitor` 静默，并清理已完成任务的工人。
4. **给用户一段可直接复制粘贴到新窗口的 3 行续跑指令**：
   ```text
   /swarm-l 请作为项目全局总管接手交接。
   项目根目录：<项目绝对路径>
   只需读取 .swarm_l/HANDOFF.md、.swarm_l/PROGRESS.md 和 .swarm_l/STYLE_CONTRACT.md，严格遵守已标【已完成】阶段免重读免重验原则，确认模型与思考强度后直接启动下一阶段。
   ```

### 场景 D：新窗口恢复续跑（接手交接）
1. **只读 3 个文件**：`.swarm_l/HANDOFF.md`、`.swarm_l/PROGRESS.md`、`.swarm_l/STYLE_CONTRACT.md`。（严禁读取旧对话日志或已完成阶段的源码/资产细节，除非 `HANDOFF.md` 明确列出了当前阶段急需解决的阻塞项）。
2. **拉起新蜂群前确认模型与思考强度**：
   - 调用 `swarm{action:"models", all:true}` 获取当前可用模型与思考强度列表。
   - 用 3–5 行向用户确认当前进度快照（已完成到哪一步、接下来要开哪一步、验收模式），并同时用 `ask_question` 询问本阶段子代理的**模型与思考强度**（将交接单里记录的上次配置放在首位 `(Recommended)` 方便一键沿用，也可自由切换）。
   - **仅当**即将启动的新阶段属于**高并发重复性批量任务**或包含**代码/图片终审**时，才先查 `deepseek_bridge.py models` 并附带询问是否启用可选的 DeepSeek API 接口及**具体要锁定的 DeepSeek 模型**（可一键沿用上次模型或重选，默认拦截淘汰模型）；其他任务不提供该选项。
3. 收到用户确认后，若模型/思考强度有变更则同步更新 `.swarm_l/PROGRESS.md` 与 `.swarm_l/HANDOFF.md`，立即按确认后的 `<USER_MODEL_ID>` 拉起全新子智能体开干（只把允许按需查阅的前序 `MANIFEST.md` 路径表写入 brief，强调“非必要不读取、严禁复验前序阶段”）。
