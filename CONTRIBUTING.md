# Contributing to swarm.L / 参与贡献

Thanks for your interest in improving **swarm.L**! Contributions of all kinds are welcome—workflow refinements, new handoff templates, English prompt variants, bug fixes, and documentation improvements.

感谢你对 **swarm.L** 的关注！欢迎任何形式的贡献，包括协作协议改进、交接模板补充、英文版提示词变体、问题修复与文档完善。

## How to Contribute / 贡献流程

1. **Fork** the repository and create a new branch from `main`.
2. Make your changes inside `skills/swarm-l/` or documentation files.
3. Validate the plugin manifest locally if you have Antigravity CLI installed:
   ```bash
   agy plugin validate .
   ```
4. Ensure you do **not** commit any personal paths, API keys, or runtime `.swarm_l/` artifacts.
5. Open a **Pull Request** describing what problem your change solves and how you tested it.

## Guidelines / 规范建议

- Keep `plugin.json` strictly within Antigravity's supported manifest fields.
- Keep `MANIFEST.template.md` concise (≤1 page) and preserve the core **non-invasive** guarantee (never alter native `/swarm` behavior).
- For major protocol changes, please open an Issue first to discuss the design.
