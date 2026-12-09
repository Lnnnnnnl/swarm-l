<p align="center">
  <img src="assets/logo.svg" alt="swarm.L logo" width="120" height="120" />
</p>

<h1 align="center">swarm.L</h1>

<p align="center">
  <strong>Long-horizon multi-agent project orchestration plugin for Google Antigravity Swarm</strong>
</p>

<p align="center">
  <a href="https://github.com/Lnnnnnnl/swarm-l/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/version-1.0.0-brightgreen.svg" alt="Version 1.0.0" />
  <img src="https://img.shields.io/badge/Antigravity-Plugin-F59E0B.svg" alt="Antigravity Plugin" />
</p>

<p align="center">
  <strong>English</strong> | <a href="./README.zh-CN.md">简体中文</a>
</p>

---

**swarm.L** is a non-invasive governance extension for Google Antigravity's native `/swarm`. It preserves **100% of native Swarm's multi-agent message-board collaboration** while adding disciplined project orchestration designed for large, multi-phase projects that span multiple context windows (games, full-stack apps, 3D pipelines, interactive worlds, and more).

> Native `/swarm` remains completely untouched. Invoke `/swarm-l` whenever you want long-horizon project governance.

---

## Core Capabilities (The 3 Guardrails)

### 1. Strict Worker Model Lock (`gemini-4-neon-xhigh`)
- Every spawned agent—authors, verifiers, integrators, stall monitors, and sub-helpers—is explicitly locked to **`Gemini 4 Neon (XHigh)`** (`gemini-4-neon-xhigh`).
- **No silent downgrade**: if quota or capacity is exhausted, affected tasks halt immediately and report the impacted member and reset window to the user instead of silently falling back to a weaker model.

### 2. Plan-Driven Execution & Frozen `【已完成】` Progress Stamps
- Converts your project design plan into a read-only baseline (`.swarm_l/PLAN.md`) and structured progress tracker (`.swarm_l/PROGRESS.md`).
- Once a phase passes verification, it is stamped **`【已完成】`**, registered with its deliverable manifest, and **immediately frozen**—subsequent agents and future windows never re-read its chat history or re-run its verification.
- Supports two sign-off modes chosen at project kickoff:
  - **Mode A (Default · User Sign-off)**: Verifier passes → Coordinator summarizes deliverables → User approves → Stamp `【已完成】` & freeze.
  - **Mode B (Auto-advance)**: Verifier confirms all acceptance criteria → Coordinator stamps `【已完成】`, freezes, and starts the next phase automatically.

### 3. Lightweight Cross-Window Handoffs + Deliverable Isolation + Lazy Pull
- **3-file window handoff**: When a chat context approaches saturation, the Coordinator updates only `PROGRESS.md`, `STYLE_CONTRACT.md`, and `HANDOFF.md`. A fresh window reads **only those 3 files** and resumes immediately—zero old chat transcripts.
- **Clean artifact isolation**: Each phase deposits pure final deliverables in `.swarm_l/artifacts/step_XX_<slug>/deliverables/` paired with a concise ≤1-page `MANIFEST.md` (zero chat dumps or temp logs).
- **Lazy Pull (on-demand asset reading)**: Downstream workers do **not** read prior phases by default. Only when integration debugging or style adaptation requires it do they consult the relevant `MANIFEST.md` and load finished deliverables directly (read-only). Upstream blockers are reported cleanly via `@coordinator [upstream-defect]`.

---

## Workflow Architecture

```mermaid
flowchart LR
    U["User Project Plan"] --> C1["Window 1: Swarm.L Coordinator"]
    C1 -->|"model: gemini-4-neon-xhigh"| W1["Step 01 Authors & Verifier"]
    W1 -->|"Pure deliverables + MANIFEST.md"| A1[".swarm_l/artifacts/step_01/"]
    A1 -->|"Verified & Frozen 【已完成】"| H["3 Handoff Files: PROGRESS + STYLE_CONTRACT + HANDOFF"]
    H -->|"Read ONLY 3 files"| C2["Window 2: New Coordinator"]
    C2 -->|"model: gemini-4-neon-xhigh"| W2["Step 02 Authors & Verifier"]
    A1 -.->|"Lazy Pull (read-only if needed)"| W2
```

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

### Option 3: Project / Workspace Scoped

Clone into your repository's `.agents/plugins/` directory to share `swarm.L` with your team automatically:

```bash
git clone https://github.com/Lnnnnnnl/swarm-l.git .agents/plugins/swarm-l
```

### Verify Installation

```bash
agy plugin validate ~/.gemini/config/plugins/swarm-l
agy plugin list
```

Or open the **Customizations** panel in Google Antigravity and verify that **swarm.L** (`swarm-l`) is enabled.

---

## Quick Start

1. **Start a new long-horizon project**
   ```text
   /swarm-l Take over my new project at <project-path>. Here is the design plan: ...
   ```
   The Coordinator initializes `.swarm_l/`, confirms your acceptance mode (Mode A or B), spawns `gemini-4-neon-xhigh` workers for Step 01, and tracks verification.

2. **Hand off before context fills up**
   ```text
   Context is getting long — please execute a swarm.L window handoff.
   ```
   The Coordinator updates `PROGRESS.md`, `STYLE_CONTRACT.md`, and `HANDOFF.md`, silences the monitor, and outputs a ready-to-paste 3-line resume prompt.

3. **Resume seamlessly in a fresh conversation window**
   ```text
   /swarm-l 请作为项目全局总管接手交接。
   项目根目录：<absolute-project-path>
   只需读取 .swarm_l/HANDOFF.md、.swarm_l/PROGRESS.md 和 .swarm_l/STYLE_CONTRACT.md，严格遵守已标【已完成】阶段免重读免重验原则，直接启动下一阶段。
   ```

---

## Generated `.swarm_l/` Workspace Layout

Inside any project orchestrated by `swarm.L`:

```text
<project-root>/.swarm_l/
├── PLAN.md                     # Original project plan (read-only baseline)
├── PROGRESS.md                 # Global phase tracker (【已完成】/【进行中】/【待开始】)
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
├── LICENSE                                         # MIT License
├── assets/
│   └── logo.svg                                    # Plugin icon
└── skills/
    └── swarm-l/
        ├── SKILL.md                                # Core Swarm.L coordinator protocol
        ├── references/
        │   ├── handoff-protocol.md                 # Artifact isolation, Lazy Pull & defect escalation
        │   └── worker-brief-templates.md           # Author, Verifier & Monitor brief templates
        └── resources/
            ├── HANDOFF.template.md                 # Window handoff template
            ├── MANIFEST.template.md                # Stage manifest template
            ├── PROGRESS.template.md                # Global progress tracker template
            └── STYLE_CONTRACT.template.md          # Cross-stage style & tech contract template
```

---

## Customization

- **Want a different locked model?** Edit `gemini-4-neon-xhigh` in [skills/swarm-l/SKILL.md](./skills/swarm-l/SKILL.md) and [skills/swarm-l/references/worker-brief-templates.md](./skills/swarm-l/references/worker-brief-templates.md) to match any model ID supported by `swarm{action:"models"}`.
- **Language note**: The core skill prompts and templates are authored in Simplified Chinese (optimized for Chinese/bilingual project plans) while fully compatible with English project codebases and prompts.

---

## Contributing

Issues and pull requests are welcome! Feel free to open an issue to suggest workflow improvements, English prompt variants, or new handoff templates.

## License

Released under the [MIT License](./LICENSE).
