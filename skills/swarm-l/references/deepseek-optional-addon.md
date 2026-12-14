# Swarm.L 可选外部接口：DeepSeek API 适配说明（Optional Add-on）

本模块是 `swarm.L` 的**纯可选外部增强接口**。
- **不配置 API Key 零影响**：未配置 `DEEPSEEK_API_KEY`（或用户选择不启用）时，`swarm.L` 100% 沿用原生蜂群模型与原有流程，无任何报错或额外步骤。
- **严格限定适用范围**：为了确保审查质量与分工合理，总管**仅在以下两类任务**向用户提供 DeepSeek API 可选项；**其他任何任务一律不提供 DeepSeek 选项**（避免干扰决策与误用）。

---

## 1. 适用边界（严格白名单 / 黑名单）

| 任务场景 | 是否提供 DeepSeek 可选项 | 说明与对应命令 |
| :--- | :---: | :--- |
| **最终蜂群验收审查 — 代码审查** | ✅ **提供可选项** | 审查源码、diff、逻辑缺陷、边界条件、安全隐患与契约一致性（`verify-code`） |
| **最终蜂群验收审查 — 图片/视觉截图审查** | ✅ **提供可选项** | 审查 UI 截图、渲染预览图、贴图/图标的布局、可读性、视觉瑕疵与风格一致性（`verify-image`） |
| **高并发、高重复性批量任务** | ✅ **提供可选项** | 大量独立且规则统一的重复任务：如批量文案/i18n 翻译、批量配置/JSON 清洗、批量标签提取、批量模板化注释/单测草稿、批量截图初筛等（`batch`） |
| **其他所有验收任务**（3D 模型拓扑/物理碰撞/骨骼动作实测、音频/视频流验收、实时运行交互调试、架构策划/产品需求评审等） | ❌ **严禁提供选项** | 直接使用用户选定的原生 Swarm 验收者，**不要询问是否接入 DeepSeek** |
| **其他所有执行任务**（核心架构设计、复杂多文件功能研发、创意设计、跨模块联调排障、状态化多轮 Agent 开发等） | ❌ **严禁提供选项** | 直接使用用户选定的原生 Swarm 执行者，**不要询问是否接入 DeepSeek** |

---

## 2. 本机配置方式（安全不入库）

**严禁**将 `DEEPSEEK_API_KEY` 写入插件目录、项目代码仓库、`.swarm_l/` 交接文档、消息板或任何会被提交到 Git 的文件。

### 方式一：环境变量（推荐）
- **Windows (PowerShell，用户级永久生效)**：
  ```powershell
  [Environment]::SetEnvironmentVariable("DEEPSEEK_API_KEY", "<your-key>", "User")
  ```
  > `deepseek_bridge.py` 在 Windows 下会自动兼容读取进程环境变量与注册表用户级环境变量（`HKCU\Environment`），无需重启整个系统即可识别。
- **macOS / Linux (`~/.zshrc` 或 `~/.bashrc`)**：
  ```bash
  export DEEPSEEK_API_KEY="<your-key>"
  ```

### 方式二：本机未跟踪配置文件（可选）
也可在仓库外的用户配置目录放置 `~/.gemini/config/swarm-l.local.json`（不会被任何插件或项目 Git 仓库追踪）：
```json
{
  "deepseek_api_key": "<your-key>",
  "deepseek_base_url": "https://api.deepseek.com"
}
```

### 可选环境变量覆盖
| 变量名 | 默认值 | 说明 |
| :--- | :--- | :--- |
| `DEEPSEEK_API_KEY` | 无（必填以启用） | DeepSeek API 密钥 |
| `DEEPSEEK_BASE_URL` | `https://api.deepseek.com` | API 端点地址 |

> **模型选择与思考强度规则（`v1.2.2`）**：
> - 为避免静默误调用已淘汰或不符合预期的模型（例如 `deepseek-v4-pro`），`verify-code`、`verify-image`、`batch` 三个子命令**强制要求显式传入 `--model <用户确认的模型ID>`**（不提供静默默认），且默认拦截已知淘汰模型（除非显式追加 `--allow-deprecated-model`）。
> - DeepSeek API 对 `deepseek-flash` 的服务端默认思考强度实际为 `high`（且 `xhigh` 会被映射为 `high`）。本脚本默认向所有三类命令显式写入 **`"reasoning_effort": "max"`** 以拉满思考深度；如需显式调整，可传入 `--reasoning-effort {max,high,low,none}`。

---

## 3. CLI 桥接脚本用法（`scripts/deepseek_bridge.py`）

脚本仅依赖 Python 3 标准库，零第三方依赖，且内建密钥脱敏保护（任何 stdout/stderr/报错均绝不输出密钥原文）。

### 3.1 检查接入状态与真实可用模型（安全只读，不泄露密钥）
```bash
python <skill_dir>/scripts/deepseek_bridge.py status
```
查看当前端点真实可用模型列表（附带 `recommended` / `vision` / `deprecated` 提示）：
```bash
python <skill_dir>/scripts/deepseek_bridge.py models
```

### 3.2 最终蜂群验收审查 — 代码终审（`verify-code`）
```bash
python <skill_dir>/scripts/deepseek_bridge.py verify-code \
  --model deepseek-flash \
  --files src/auth.ts src/router.ts \
  --style-contract .swarm_l/STYLE_CONTRACT.md \
  --criteria "验证鉴权边界条件、错误处理与接口一致性" \
  --output .swarm_l/artifacts/step_02_backend/deepseek_code_review.md
```
也可传入 `--diff changes.patch` 或 `--git-diff <repo_path>`，并可附加 `--fail-on-reject`（返回 `VERDICT: FAIL` 时以非零码退出）。

### 3.3 最终蜂群验收审查 — 图片/截图终审（`verify-image`）
```bash
python <skill_dir>/scripts/deepseek_bridge.py verify-image \
  --model deepseek-flash \
  --images ui_home.png ui_settings.png \
  --style-contract .swarm_l/STYLE_CONTRACT.md \
  --criteria "检查深浅主题对比度、对齐排版、文字截断及是否符合 STYLE_CONTRACT 色板" \
  --output .swarm_l/artifacts/step_03_ui/deepseek_image_review.md
```
> 注意：`verify-image` 会无条件拒绝纯文本模型（如 `deepseek-v4-pro`），且必须由用户显式确认支持视觉多模态的模型（如 `deepseek-flash`，支持 PNG / JPEG / WebP / GIF）。

### 3.4 高并发重复性批量任务（`batch`）
准备每行一条独立任务的 JSONL 输入文件（例如 `batch_in.jsonl`）：
```jsonl
{"id": "str_001", "prompt": "Translate to en-US JSON value: 保存并继续"}
{"id": "str_002", "prompt": "Translate to en-US JSON value: 取消并返回"}
```
（如为批量图片任务，可为每条记录附带 `"images": ["path/to/img.png"]`。）

执行高并发批处理（支持 `--resume` 断点续跑与 429/5xx 自动指数退避重试）：
```bash
python <skill_dir>/scripts/deepseek_bridge.py batch \
  --model deepseek-flash \
  --input batch_in.jsonl \
  --output batch_out.jsonl \
  --system "你是本地化批处理助手，只输出合法 JSON 对象，不加解释。" \
  --concurrency 10 \
  --resume
```

---

## 4. 密钥安全与防泄露铁律

1. **绝不落盘到仓库**：不要把 `DEEPSEEK_API_KEY` 写入 `.swarm_l/` 文档、`plugin.json`、代码文件、`.env`（若被 Git 跟踪）或提交历史。
2. **绝不回显到对话或消息板**：总管和子智能体严禁运行 `echo $DEEPSEEK_API_KEY`、`Get-ChildItem Env:DEEPSEEK*` 打印明文值，也严禁把密钥粘贴进 `post_message` 或 `brief`。
3. **只用 `status` 探活**：判断本机是否已配置 DeepSeek API 一律只调用 `deepseek_bridge.py status`。
