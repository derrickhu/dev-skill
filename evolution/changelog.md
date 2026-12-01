# Skill 研发体系演进日志

## 2026-12-01 — v1.0.0 体系建库与全量纳管

- 完成业界前沿游戏研发 Skill 调研（Agent Skills Open Standard、`awesome-gamedev-agent-skills` Router+正交分层、`Unity-Technologies/skills` 29-Skill 工程实践、Anthropic `skill-creator` Eval/Benchmark、`skill-graph` 元数据与漂移审计闭环）。
- 建立 7 层分目录体系（`00-meta` → `06-release` + `99-archive`）与 `rules/` 红线层。
- 纳管本机全部 8 个现有 Skill 与 4 条全局 Rules，其中 `gemini-image-gen` 归档至 `99-archive`。
- 修复历史漂移：
  - `game-art-pipeline`：清理底部残留的「默认内置 GenerateImage」矛盾，全文统一 Vertex AI 优先。
  - `game-sfx-gen`：`gen_sfx.py` 增强 `~/.config/dk-skills/game-sfx-gen/api_key.local` 隔离读取，避免秘钥进入 Git 仓。
- 新增 15 个覆盖全研发链路的 Skill（路由器、造 Skill、自迭代演化、竞品视频调研、立项策划、数值经济、团结/Unity、PixiJS/TS、手感打击感、TapTap 适配、CDN 分包、多端构建、QA 验收、性能内存、提审合规与软著）。
- 落地确定性治理 CLI `scripts/skillctl.py`（`lint` / `build-registry` / `route` / `test-routing` / `new` / `sync` / `doctor`）。
