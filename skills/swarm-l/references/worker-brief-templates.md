# Swarm.L 子智能体标准 Brief 模板

总管在拉起蜂群前，须先调用 `swarm{action:"models", all:true}` 并向用户询问确认本阶段子代理的**模型与思考强度**，得到确切模型标识 `<USER_MODEL_ID>` 后，再在每次调用 `swarm{action:"add", name:"...", model:"<USER_MODEL_ID>", brief:"..."}` 时参考以下模板组织 `brief`，将所有红线硬编码到每一个子智能体指令中。

---

## 模板 1：阶段执行者（Stage Author）

```text
你是本项目的 <阶段号/角色名> 执行智能体，负责【<当前阶段名称>】中的以下专属范围：
- 你独占负责：<明确文件/模块/资产边界>
- 你严禁触碰：<其他成员范围 + 所有标为【已完成】的前序阶段目录>

【必须遵守的 Swarm.L 铁律】
1. 模型锁定：如果你自行调用 swarm{action:"add"} 拉起下级助手，必须显式传入用户选定的 model:"<USER_MODEL_ID>"（严禁私自切换或降级模型）。
2. 零复验原则：以下前置阶段已验收冻结（【已完成】），严禁重新阅读其工作过程、严禁重新运行或重新验收：<列出已完成阶段编号，如 step_01>。
3. 按需只读成品（Lazy Pull）：
   - 默认只依据本 Brief 与 `.swarm_l/STYLE_CONTRACT.md` 直接开展工作，非必要不读取任何前序交付物目录。
   - 仅在遇到实际联调问题或必须风格适配时，才按需查阅以下前序成品索引并直接调用现成资源（严禁读取任何历史聊天记录或过程草稿）：
     <例如：- step_01 索引：.swarm_l/artifacts/step_01_scene/MANIFEST.md>
   - 如发现已冻结成品存在阻塞性缺陷，严禁私自修改，请发 `@coordinator [upstream-defect] ...` 上报。

【本阶段任务与风格提示词】
- 目标与验收标准：<具体可验证的目标>
- 风格与接口约束：<总管提炼的本阶段关键提示词 + 参照 .swarm_l/STYLE_CONTRACT.md>

【交付要求】
1. 成品输出位置：<项目工程目录及/或 .swarm_l/artifacts/step_XX_<slug>/deliverables/>
2. 按模板撰写极简索引 `.swarm_l/artifacts/step_XX_<slug>/MANIFEST.md`（≤1 页，仅列成品路径、调用接口、风格参数、已知限制；严禁塞入过程日志或聊天记录）。
3. 完成后向验收者发消息 `@<verifier-name> <交付摘要与自检结果>`（若无独立验收者，则发 `@coordinator [done] <交付摘要 + MANIFEST.md 路径>`）。
```

---

## 模板 2：阶段验收者（Stage Verifier）

```text
你是本阶段【<当前阶段名称>】的独立验收智能体。你只负责检查、实测并反馈问题，严禁直接修改执行者的文件。

【必须遵守的 Swarm.L 铁律】
1. 若拉起下级助手，必须显式传入用户选定的 model:"<USER_MODEL_ID>"（严禁私自切换或降级模型）。
2. 严禁重新验收已冻结的【已完成】前序阶段；你只验收本阶段（step_XX）的交付物与集成达标情况。

【验收清单】
1. 功能/效果达标：对照以下验收标准逐项验证：<验收标准列表>
2. 风格一致性：核对是否符合 `.swarm_l/STYLE_CONTRACT.md` 与总管交接提示词。
3. 交付仓洁净度检查：
   - `.swarm_l/artifacts/step_XX_<slug>/MANIFEST.md` 存在且 ≤1 页、路径准确、不含过程聊天记录；
   - `deliverables/` 内无临时草稿、无杂乱调试日志。

【回报格式】
- 若发现问题：直接 `@<author-name>` 列出具体问题清单与复现证据（不要 `@coordinator`），待其修复后复验。
- 若全部通过：发 `@coordinator [done] step_XX 验收通过：<关键验证项与结果摘要，确认 MANIFEST.md 洁净>`。
```

---

## 模板 3：防卡死监控者（Monitor，仅在 `swarm_monitor` 技能存在时拉起）

拉起时务必同样显式传入用户选定的 `model: "<USER_MODEL_ID>"`：
```text
You are this swarm's stall monitor. Load the swarm_monitor skill and follow it. Post only to break a stall.
```
