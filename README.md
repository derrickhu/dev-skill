# dev-skill — 游戏研发统一 Skill 体系

面向 `dk_proj` 多引擎、多平台游戏研发的**分层、分目录、可自迭代演化** Cursor Agent Skill 统一管理仓库。

## 1. 设计依据（结合业界前沿与本团队实践）

综合 2026 业界四项主流范式，并结合本团队「**团结/Unity 2022.3 + PixiJS/TS 双引擎、微信/抖音/TapTap 多端小游戏、Vertex/ElevenLabs/视频抽帧 AI 美术音频管线**」的真实画像定制：

1. **开放标准 + 三级渐进披露**（Agent Skills Open Standard）：每个 Skill 为独立目录（`SKILL.md` + `scripts/` + `references/`），`SKILL.md` 严格控制在 500 行内，执行逻辑下沉脚本不占上下文。
2. **Router + 正交分层**（借鉴 `awesome-gamedev-agent-skills` 与 `Unity-Technologies/skills`）：引擎层互斥（一次只加载一个引擎），策划、美术音频、平台、质检、发布按需叠加，避免平铺爆炸导致描述截断与误触发。
3. **两类 Skill 差异治理**（借鉴 Anthropic `skill-creator`）：区分 `capability_uplift`（能力增强型，随模型变强可瘦身或退休）与 `studio_workflow`（团队流程固化型，重点盯配置/路径漂移）。
4. **确定性门禁 + Keep-or-Revert 自迭代**（借鉴 `skill-graph`）：每个 Skill 配 `meta.json` 与 `evals.json`，通过 `scripts/skillctl.py` 做静态体检、漂移扫描、路由回归与安全同步。

## 2. 分层目录地图

```
dev-skill/
├── rules/                                  # 全局红线层（对应 ~/.cursor/rules/*.mdc，始终生效）
├── skills/
│   ├── 00-meta/                            # L0 元治理：路由、造 Skill、自迭代演化
│   │   ├── gamedev-router/
│   │   ├── skill-author/
│   │   └── skill-evolver/
│   ├── 01-design/                          # L1 立项、竞品参考视频、策划与数值经济
│   │   ├── game-research-ref/
│   │   ├── game-design-doc/
│   │   └── game-balance-economy/
│   ├── 02-engine/                          # L2 引擎专属（互斥）+ 通用玩法手感
│   │   ├── unity-tuanjie/
│   │   ├── pixijs-ts-minigame/
│   │   └── gameplay-feel-juice/
│   ├── 03-art-audio/                       # L3 美术、逐帧动画、抠图与短音效管线
│   │   ├── vertex-media/
│   │   ├── game-art-pipeline/
│   │   ├── game-anim-pipeline/
│   │   ├── remove-background/
│   │   └── game-sfx-gen/
│   ├── 04-platform/                        # L4 微信/抖音/TapTap 适配、导出、日志与 CDN
│   │   ├── wechat-minigame-export/
│   │   ├── wechat-devtools-logs/
│   │   ├── taptap-minigame-adapt/
│   │   ├── minigame-cdn-subpkg/
│   │   └── minigame-multiplatform-build/
│   ├── 05-qa-ops/                          # L5 构建验证、测试闭环与性能内存调优
│   │   ├── game-qa-verification/
│   │   └── game-perf-memory/
│   ├── 06-release/                         # L6 提审合规、商店发布与软著材料
│   │   └── minigame-release-compliance/
│   └── 99-archive/                         # L9 废弃归档（不同步到 Cursor）
│       └── gemini-image-gen/
├── schemas/                                # meta.json 与 evals.json JSON Schema
├── templates/                              # 新增 Skill 脚手架模板
├── scripts/skillctl.py                     # 统一治理 CLI（零外部依赖）
├── evolution/                              # 自迭代需求池、演进日志与体检报告
└── registry.json                           # 自动生成的全仓索引与依赖图
```

## 3. 日常管理命令（`scripts/skillctl.py`）

```bash
cd /Users/huyi/dk_proj/dev-skill

# 全仓健康体检（静态 lint + 漂移检测 + 重建 registry + 触发路由评测 + 生成报告）
python3 scripts/skillctl.py doctor

# 新建一个 Skill 骨架（自动生成 SKILL.md / meta.json / evals.json）
python3 scripts/skillctl.py new 02-engine/godot-2d --summary "Godot 4 2D 开发与导出"

# 模拟路由器，检查某句需求会命中哪些 Skill
python3 scripts/skillctl.py route "TapTap 真机黑屏怎么排查" --project /Users/huyi/dk_proj/xiaochu2

# 预览 / 执行同步到 Cursor（以软链挂载活跃 Skill 到 ~/.cursor/skills/，自动保护本地秘钥）
python3 scripts/skillctl.py sync --dry-run --include-rules
python3 scripts/skillctl.py sync --apply --include-rules
```

## 4. 秘钥安全约定

- 任何 API Key（如 `api_key.local`、`.env`、`sa.json`）**严禁进入本仓库**（`.gitignore` 与 `lint` 双重拦截）。
- 本机秘钥统一存放在 `~/.config/dk-skills/<skill>/api_key.local` 或 `~/.config/vertex/config.json`；`sync --apply` 会自动将旧 `~/.cursor/skills/*/api_key.local` 安全迁移到 `~/.config/dk-skills/`（权限 `600`）后再建软链。

## 5. 自迭代演化闭环

1. **采集**：实战中踩过 ≥2 轮排查的坑，或新沉淀出的通用脚本，立刻登记到 `evolution/backlog.json` 或直接改入对应 Skill。
2. **门禁**：改动后必跑 `python3 scripts/skillctl.py doctor`，确保 `lint` 0 错误、触发路由回归不掉分。
3. **晋升/归档**：`draft` 验证通过后改 `active` + `cursor_sync: true`；被替代的 Skill 迁入 `skills/99-archive/` 并填 `replaced_by`，执行 `sync --apply` 自动从 Cursor 卸载旧软链。
