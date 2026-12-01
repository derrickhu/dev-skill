---
name: skill-author
description: >-
  Create, edit, lint, and sync Cursor Agent Skills within the layered dev-skill
  repository. Use when authoring a new game-dev skill, refactoring existing
  skills, migrating project-local skills into dev-skill, or syncing skills and
  rules into ~/.cursor/.
---

# Skill Author（规范化创建与维护 Skill）

所有自研 Cursor Skill 统一在 `/Users/huyi/dk_proj/dev-skill` 分层管理，再通过 `skillctl.py sync` 以软链同步到 `~/.cursor/skills/`。禁止直接在 `~/.cursor/skills/` 里零散手写而不回流仓库。

## 分层选址规则

| 目录 | 归属内容 |
|---|---|
| `skills/00-meta/` | 路由、造 Skill、自迭代治理 |
| `skills/01-design/` | 竞品调研、立项策划、数值与经济 |
| `skills/02-engine/` | 引擎专属（Unity/团结、PixiJS/TS、Godot）与通用玩法手感 |
| `skills/03-art-audio/` | 生图、美术管线、动画、抠图、音效、音频 |
| `skills/04-platform/` | 微信/抖音/TapTap/快手/华为导出、适配、日志、CDN、分包 |
| `skills/05-qa-ops/` | 构建验证、单测、性能与内存调优 |
| `skills/06-release/` | 提审合规、商店发布、软著与上架运维 |
| `skills/99-archive/` | 废弃归档（`lifecycle: deprecated`，`cursor_sync: false`） |

## 新增 Skill 标准工作流

```
- [ ] 1. 判断归属层与类型（capability_uplift 能力增强 vs studio_workflow 流程固化）
- [ ] 2. 用脚手架建骨架（生成 SKILL.md + meta.json + evals.json）
- [ ] 3. 编写精炼 SKILL.md（<500 行，第三人称 description，含 WHAT + WHEN）
- [ ] 4. 补齐 meta.json 关系/真相源 与 evals.json 正负触发用例
- [ ] 5. 运行 lint + build-registry + test-routing 验证全绿
- [ ] 6. 如需立即生效，执行 sync 同步到 Cursor
```

### 常用命令

```bash
cd /Users/huyi/dk_proj/dev-skill

# 1. 创建新 Skill 骨架
python3 scripts/skillctl.py new 02-engine/godot-2d-minigame --summary "Godot 4 2D 小游戏开发与导出"

# 2. 静态体检 + 重建索引 + 触发路由回归
python3 scripts/skillctl.py doctor

# 3. 预览同步到 Cursor（确认无误后再加 --apply）
python3 scripts/skillctl.py sync --dry-run --include-rules
python3 scripts/skillctl.py sync --apply --include-rules
```

## 编写质量红线

- **目录名 = frontmatter `name` = `meta.json` 的 `id`**，全小写连字符，≤ 64 字符。
- **渐进式披露**：`SKILL.md` 控制在 500 行以内（建议 80–220 行）；长参考表放同级 `references/`，确定性操作封装进 `scripts/`。
- **第三人称、带触发词的 `description`**：同时写清「做什么」和「什么时候触发」，防止模型漏触发。
- **绝不把秘钥放进仓库**：API key 统一存 `~/.config/dk-skills/<skill>/api_key.local` 或环境变量，`lint` 会自动扫描拦截。
- **明确区分 Rule 与 Skill**：跨工程必须永远遵守的简短红线进 `rules/*.mdc`；有步骤、有脚本、按需触发的工作流进 `skills/`。
