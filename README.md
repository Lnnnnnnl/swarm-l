<p align="center">
  <img src="assets/logo.svg" alt="swarm.L logo" width="120" height="120" />
</p>

<h1 align="center">swarm.L</h1>

<p align="center">
  <strong>Long-horizon multi-agent project orchestration plugin for Google Antigravity Swarm</strong>
</p>

<p align="center">
  <a href="https://github.com/Lnnnnnnl/swarm-l/releases"><img src="https://img.shields.io/github/v/release/Lnnnnnnl/swarm-l?color=brightgreen&label=release" alt="Latest Release" /></a>
  <a href="https://github.com/Lnnnnnnl/swarm-l/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/Google%20Antigravity-Plugin-F59E0B.svg" alt="Google Antigravity Plugin" />
  <a href="https://github.com/Lnnnnnnl/swarm-l/stargazers"><img src="https://img.shields.io/github/stars/Lnnnnnnl/swarm-l?style=social" alt="GitHub Stars" /></a>
</p>

<p align="center">
  <strong>English</strong> | <a href="./README.zh-CN.md">简体中文</a>
</p>

---

**swarm.L** is a non-invasive governance plugin for **Google Antigravity's native `/swarm`**. It preserves **100% of native Swarm's multi-agent message-board collaboration** while adding interactive worker model & thinking-effort selection, strict anti-downgrade locking, frozen milestone tracking, 3-file cross-window handoffs, and an **optional zero-impact DeepSeek API add-on** strictly scoped to final code/image verification and high-concurrency repetitive batch work.

> Native `/swarm` stays 100% untouched. Use `/swarm` for quick ad-hoc swarms, and invoke `/swarm-l` whenever you need disciplined, multi-window project orchestration.

---

## Why swarm.L? (Native `/swarm` vs `swarm.L`)

Long-running multi-agent projects often break down in predictable ways: **context bloat** across windows, **uncontrolled or silently downgraded worker models**, and **wasteful re-verification** of already-finished work. `swarm.L` solves all of them by design:

| Dimension | Native `/swarm` | `swarm.L` (`/swarm-l`) |
| :--- | :--- | :--- |
| **Multi-agent message board** | Full native Swarm capabilities | **100% preserved** (authors, verifiers, monitors, channels, worktrees) |
| **Worker model & thinking effort** | Implicit default unless specified | **Interactive pre-launch prompt**: queries live `swarm{action:"models", all:true}`, asks you for **Model + Thinking Effort** before spinning up each swarm, locks all workers explicitly, and halts instead of silently downgrading on quota hits |
| **Milestone & progress tracking** | Conversation-scoped | Plan-driven `.swarm_l/PLAN.md` + `.swarm_l/PROGRESS.md` with frozen `【已完成】` stamps |
| **Cross-window handoff** | Manual recap / re-reading long history | **3-file lightweight handoff** (`PROGRESS.md`, `STYLE_CONTRACT.md`, `HANDOFF.md`) + 3-line resume prompt |
| **Deliverable isolation** | Mixed across chat & repo | Isolated per-stage `.swarm_l/artifacts/step_XX_<slug>/deliverables/` + concise ≤1-page `MANIFEST.md` |
| **Prior-stage reads** | Workers often re-read & re-verify past work | **Zero re-read / zero re-verify** on frozen stages; **Lazy Pull** read-only assets only when integration or style matching requires it |
| **Optional DeepSeek API add-on** | Not included | **Opt-in & zero-impact**: strictly gated to **final code/image review** and **high-concurrency repetitive batches**; completely invisible & unused on all other tasks or when unconfigured |

---

## Core Capabilities (The 3 Hard Guardrails + Optional DeepSeek Add-on)

### 1. Interactive Model & Thinking-Effort Selection + Strict Lock
- **Pre-launch prompt**: Before spinning up a swarm (at project kickoff, new stage launch, or cross-window resume), the Coordinator calls `swarm{action:"models", all:true}` to inspect real available models and prompts you to choose both the **Worker Model** and **Thinking Effort** (e.g., `XHigh` / `High` / `Medium` / `Low`, with an easy 1-click option to keep your previous stage's choice on resume—or switch per stage/role).
- **Strict enforcement**: Every spawned agent—authors, verifiers, integrators, hotfix workers, stall monitors, and nested sub-helpers—explicitly receives your chosen `model` ID.
- **Zero silent downgrade**: If quota or capacity runs out, affected tasks pause immediately and report the impacted worker and reset time so you decide whether to wait or switch models explicitly.

### 2. Plan-Driven Execution & Frozen `【已完成】` Stamps
- Archives your design doc into a read-only baseline (`.swarm_l/PLAN.md`) and decomposes it into `.swarm_l/PROGRESS.md`.
- Verified phases are stamped **`【已完成】`**, linked to their deliverable manifest, and **immediately frozen**—eliminating repeated re-checks and wasted tokens.
- Choose your preferred approval mode at kickoff:
  - **Mode A (Default · User Sign-off)**: Verifier passes → Coordinator summarizes deliverables → You approve → Stamp `【已完成】` & freeze.
  - **Mode B (Auto-advance)**: Verifier confirms all acceptance criteria → Coordinator stamps `【已完成】`, freezes, and launches the next stage automatically.

### 3. Lightweight Cross-Window Handoff + Deliverable Isolation + Lazy Pull
- **3-file window handoff**: When a chat window gets long, the Coordinator updates only `PROGRESS.md`, `STYLE_CONTRACT.md`, and `HANDOFF.md`. A fresh window reads **only those 3 files** and picks up immediately with zero legacy transcript baggage.
- **Clean artifact isolation**: Each stage stores final deliverables in `.swarm_l/artifacts/step_XX_<slug>/deliverables/` paired with a ≤1-page `MANIFEST.md` (zero chat dumps or temp logs).
- **Lazy Pull (on-demand asset reading)**: Downstream agents work independently from their Brief + `STYLE_CONTRACT.md`. Only when integration debugging or visual/style alignment requires it do they consult a prior `MANIFEST.md` and read finished deliverables (read-only). Blocking upstream defects are escalated via `@coordinator [upstream-defect]`.

### 4. Optional External Interface: DeepSeek API (`v1.2.2`, Opt-in & Zero-Impact)
- **Completely optional**: Works out of the box **without** a DeepSeek API key. If `DEEPSEEK_API_KEY` is not set (or you decline), `swarm.L` runs 100% natively with zero friction.
- **Mandatory DeepSeek model selection + default `max` reasoning effort + deprecated-model guard (`v1.2.2`)**: Whenever DeepSeek is offered, the Coordinator first runs `deepseek_bridge.py models`, asks you to explicitly pick which DeepSeek model to lock (highlighting recommended models like `deepseek-flash` and flagging deprecated models like `deepseek-v4-pro`), and passes `--model <your-choice>` explicitly on every invocation. The CLI **requires `--model`** (no silent defaults), **explicitly sends `"reasoning_effort": "max"` by default** across `verify-code`, `verify-image`, and `batch` (overrideable via `--reasoning-effort {max,high,low,none}`), and **blocks deprecated models by default** so outdated models are never called accidentally.
- **Strict task-type gating** (never offered on ineligible work):
  - ✅ **Offered ONLY for**:
    1. **Final swarm review — Code verification** (`verify-code`): static code/diff bug, security, and contract review.
    2. **Final swarm review — Image / UI screenshot verification** (`verify-image`): visual layout, readability, artifact, and style-contract review via multimodal DeepSeek (`deepseek-flash`).
    3. **High-concurrency repetitive batch work** (`batch`): independent templated batch jobs (e.g., bulk i18n translation, batch JSON/config normalization, bulk tagging, repetitive boilerplate extraction) with concurrency & `--resume`.
  - ❌ **NEVER offered for**: 3D/physics/animation runtime verification, audio/video review, interactive browser/engine debugging, architecture design, core feature implementation, creative work, or complex multi-file debugging.
- **Zero-dependency & secret-safe CLI**: Bundled at `skills/swarm-l/scripts/deepseek_bridge.py` (Python 3 standard library only). Reads `DEEPSEEK_API_KEY` strictly from environment variables (or untracked `~/.gemini/config/swarm-l.local.json`) and **never prints, logs, or commits your key**. See [deepseek-optional-addon.md](./skills/swarm-l/references/deepseek-optional-addon.md).

---

## Workflow Architecture

```mermaid
flowchart LR
    U["User Project Plan"] --> C1["Window 1: Swarm.L Coordinator"]
    C1 -->|"Ask User: Model + Thinking Effort"| W1["Step 01 Authors & Verifier"]
    W1 -.->|"Opt-in ONLY: Code/Image Final Review or Repetitive Batch"| DS["Optional DeepSeek API Bridge"]
    W1 -->|"Pure deliverables + MANIFEST.md"| A1[".swarm_l/artifacts/step_01/"]
    A1 -->|"Verified & Frozen 【已完成】"| H["3 Handoff Files: PROGRESS + STYLE_CONTRACT + HANDOFF"]
    H -->|"Read ONLY 3 files"| C2["Window 2: New Coordinator"]
    C2 -->|"Confirm / Change Model + Thinking Effort"| W2["Step 02 Authors & Verifier"]
    A1 -.->|"Lazy Pull (read-only if needed)"| W2
```

---

## Best-Fit Use Cases

- **Multi-stage Game & 3D Pipelines** (Godot, Unity, Blender): Step 01 scene & environment modeling → Step 02 character rigging & animation → Step 03 UI & HUD matching existing visual style via `STYLE_CONTRACT.md` + Lazy Pull (with optional DeepSeek visual screenshot review on Step 03 UI).
- **Large Full-Stack Applications**: Database schema & API contracts → Backend services → Frontend components → E2E verification across separate context windows without architectural drift (with optional DeepSeek final code review or bulk i18n batching).
- **Complex Research & Engineering Refactors**: Incremental module-by-module migrations where verified modules must stay frozen while later modules build on top of clean manifests.

---

## Installation

### Option 1: Antigravity CLI (Recommended)

```bash
agy plugin install https://github.com/Lnnnnnnl/swarm-l
```

### Option 2: Manual Git Clone (Global)

- **macOS / Linux**:
  ```bash
  git clone https://github.com/Lnnnnnnl/swarm-l.git ~/.gemini/config/plugins/swarm-l
  ```
- **Windows (PowerShell)**:
  ```powershell
  git clone https://github.com/Lnnnnnnl/swarm-l.git "$env:USERPROFILE\.gemini\config\plugins\swarm-l"
  ```

### Option 3: Project / Workspace Scoped (Team Sharing)

Clone into your repository's `.agents/plugins/` folder so every teammate gets `swarm.L` automatically:

```bash
git clone https://github.com/Lnnnnnnl/swarm-l.git .agents/plugins/swarm-l
```

### Optional: Configure DeepSeek API (Skip if Not Needed)

Set `DEEPSEEK_API_KEY` as a local environment variable (never commit keys into any repository):

- **Windows (PowerShell)**:
  ```powershell
  [Environment]::SetEnvironmentVariable("DEEPSEEK_API_KEY", "<your-deepseek-api-key>", "User")
  ```
- **macOS / Linux**:
  ```bash
  export DEEPSEEK_API_KEY="<your-deepseek-api-key>"
  ```
- **Verify safely** (never prints your key):
  ```bash
  python ~/.gemini/config/plugins/swarm-l/skills/swarm-l/scripts/deepseek_bridge.py status
  ```

### Verify Installation

```bash
agy plugin validate ~/.gemini/config/plugins/swarm-l
agy plugin list
```

Or open the **Customizations** panel in Google Antigravity and confirm **swarm.L** (`swarm-l`) is enabled.

---

## Quick Start

1. **Start a new long-horizon project**
   ```text
   /swarm-l Take over my new project at <project-path>. Here is the design plan: ...
   ```
   The Coordinator queries available models, asks you to pick your **Worker Model**, **Thinking Effort**, and **Acceptance Mode (Mode A/B)**, initializes `.swarm_l/`, and launches Step 01 workers locked to your selection.

2. **Hand off before context fills up**
   ```text
   Context is getting long — please execute a swarm.L window handoff.
   ```
   The Coordinator updates `PROGRESS.md`, `STYLE_CONTRACT.md`, and `HANDOFF.md`, silences the monitor, and outputs a ready-to-paste 3-line resume prompt.

3. **Resume seamlessly in a fresh conversation window**
   ```text
   /swarm-l 请作为项目全局总管接手交接。
   项目根目录：<absolute-project-path>
   只需读取 .swarm_l/HANDOFF.md、.swarm_l/PROGRESS.md 和 .swarm_l/STYLE_CONTRACT.md，严格遵守已标【已完成】阶段免重读免重验原则，确认模型与思考强度后直接启动下一阶段。
   ```

---

## Generated `.swarm_l/` Workspace Layout

Inside any project orchestrated by `swarm.L`:

```text
<project-root>/.swarm_l/
├── PLAN.md                     # Original project plan (read-only baseline)
├── PROGRESS.md                 # Global phase tracker + chosen model & thinking effort
├── HANDOFF.md                  # Single entry point for resuming in a new window
├── STYLE_CONTRACT.md           # Concise visual/technical/interface contract (<= 2 pages)
└── artifacts/                  # Isolated final deliverables per phase
    ├── step_01_<slug>/
    │   ├── MANIFEST.md         # <= 1 page concise index (paths, interfaces, constraints)
    │   └── deliverables/       # Clean final assets (no chat history or temp logs)
    └── step_02_<slug>/
        ├── MANIFEST.md
        └── deliverables/
```

---

## Plugin Repository Layout

```text
swarm-l/
├── plugin.json                                     # Antigravity plugin manifest
├── README.md                                       # English documentation
├── README.zh-CN.md                                 # Simplified Chinese documentation
├── CONTRIBUTING.md                                 # Contribution guide
├── LICENSE                                         # MIT License
├── assets/
│   └── logo.svg                                    # Plugin icon
└── skills/
    └── swarm-l/
        ├── SKILL.md                                # Core Swarm.L coordinator protocol
        ├── scripts/
        │   └── deepseek_bridge.py                  # Optional DeepSeek API CLI (code/image review & repetitive batch)
        ├── references/
        │   ├── deepseek-optional-addon.md          # Optional DeepSeek scope rules, setup & security guide
        │   ├── handoff-protocol.md                 # Artifact isolation, Lazy Pull & defect escalation
        │   └── worker-brief-templates.md           # Author, Verifier, Monitor & optional DeepSeek brief templates
        └── resources/
            ├── HANDOFF.template.md                 # Window handoff template
            ├── MANIFEST.template.md                # Stage manifest template
            ├── PROGRESS.template.md                # Global progress tracker template
            └── STYLE_CONTRACT.template.md          # Cross-stage style & tech contract template
```

---

## FAQ & Customization

- **Does `swarm.L` modify or override native `/swarm`?**
  No. Native `/swarm` keeps working exactly as before. `swarm.L` is strictly opt-in via `/swarm-l`.
- **Do I need a DeepSeek API key to use `swarm.L`?**
  No! The DeepSeek interface is 100% optional. Without `DEEPSEEK_API_KEY`, `swarm.L` works seamlessly with native Antigravity Swarm models alone.
- **When does `swarm.L` offer the DeepSeek option?**
  **Strictly** in two cases: (1) final swarm review of **code** or **images/UI screenshots**, and (2) **high-concurrency repetitive batch** subtasks. For all other work (3D/physics/animation verification, architecture, core coding, creative design, interactive debugging), the DeepSeek option is intentionally never shown.
- **How do I choose or change the worker model and thinking effort?**
  You don't need to edit any files! `swarm.L` automatically calls `swarm{action:"models", all:true}` and asks you to choose the **Worker Model** and **Thinking Effort** before launching a swarm (and gives you a 1-click option to keep or switch models on each new phase/window).
- **Can I assign different models to authors vs. verifiers?**
  Yes! When prompted before launching the swarm, simply specify per-role preferences (e.g., high-thinking flagship for Verifier, fast model for simple Authors) and the Coordinator will lock each role accordingly.

---

## Contributing

Contributions, workflow ideas, and PRs are warmly welcome! See [CONTRIBUTING.md](./CONTRIBUTING.md) to get started.

If `swarm.L` helps you ship large multi-agent projects cleanly, please consider giving the repo a **Star** ⭐ so others can discover it!

## License

Released under the [MIT License](./LICENSE).
