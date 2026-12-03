# dev-skill — 游戏研发统一 Skill 体系

面向 `dk_proj` 多引擎、多平台游戏研发的**分层、分目录、可自迭代演化** Cursor Agent Skill 统一管理仓库（当前 **v1.4.0**）。

## 1. 设计依据（融合 2026 业界顶级标杆与本团队实践）

融合五项业界前沿范式，并针对本团队「**团结/Unity 2022.3 + PixiJS/TS 双引擎、微信/抖音/TapTap 多端小游戏、Vertex/ElevenLabs/视频抽帧 AI 美术音频管线**」深度定制：

1. **开放标准 + 三级渐进披露**（Agent Skills Open Standard）：`SKILL.md`（≤500 行）+ `scripts/` + `references/`（品类模板等长参考按需读取，不制造顶层噪音）。
2. **Router + 正交分层 + 防膨胀控制**（借鉴 `awesome-gamedev-agent-skills`）：引擎互斥、能力叠加；优先合并/下沉 `references/` 防止重复膨胀，确有独立需要时可自由新增顶层 Skill，并支持 `sync --profile full|core|unity|pixi` 按主力栈精准挂载。
3. **工程纪律闭环**（融合 `obra/superpowers` 精髓）：`plan-and-review`（轻量规划 + 两阶段审查）、`systematic-debugging`（四阶段根因排错）、`game-qa-verification`（未见新鲜命令输出严禁宣称完成）。
4. **原型快验与品质底线**（融合 `Unity-Technologies/skills` 的 `craft-game-floors`）：`game-prototype-floors` 管住从单问题白盒原型到 F1–F6 运行包 Done Gate 的逐层门槛。
5. **真评测与自迭代闭环**（融合 Anthropic `skill-creator` 2.0 + `skill-graph`）：区分 `capability_uplift` 与 `studio_workflow`；支持静态 `lint`、漂移拦截、路由回归、`eval-plan` A/B 盲测打分卡与 `capture` 一键踩坑入池。

## 2. 分层目录地图（29 个 Skill：28 活跃 + 1 归档；5 条 Rules）

```text
dev-skill/
├── rules/                                  # 全局红线层（5 条 .mdc，始终生效）
├── skills/
│   ├── 00-meta/                            # L0 元能力与工程纪律（4）
│   │   ├── gamedev-router/                 # 总路由器（工程指纹 + 意图路由）
│   │   ├── plan-and-review/                # 轻量任务规划 + 两阶段自审
│   │   ├── skill-author/                   # 规范化造/改/校验/同步 Skill
│   │   └── skill-evolver/                  # 自迭代演化（踩坑回流、漂移、A/B 评测）
│   ├── 01-design/                          # L1 立项、竞品、原型底线与数值（4）
│   │   ├── game-research-ref/              # 榜单调研 + asset_manager 高清视频采集
│   │   ├── game-design-doc/                # 策划规范 + references/（塔防肉鸽 / 消除二合模板）
│   │   ├── game-prototype-floors/          # 单问题白盒原型 + F1–F6 品质底线 Done Gate
│   │   └── game-balance-economy/           # 数值公式、局外养成循环与仿真验证
│   ├── 02-engine/                          # L2 引擎专属（互斥）+ 通用 UI/手感（4）
│   │   ├── unity-tuanjie/                  # 团结/Unity 2022.3、ArtCdn、无头编检
│   │   ├── pixijs-ts-minigame/             # PixiJS + TS + Vite 架构、解耦与 Vitest
│   │   ├── minigame-ui-ux/                 # 竖屏安全区、胶囊避让、uGUI/Pixi UI 规范
│   │   └── gameplay-feel-juice/            # 顿帧、震屏、闪白、挤压拉伸与音画协同
│   ├── 03-art-audio/                       # L3 美术、动画与音频管线（6）
│   │   ├── vertex-media/
│   │   ├── colab-gpu-studio/               # Colab 远端算力（MiniMax-H3 视频 + See-Through/BiRefNet/LivePortrait/Qwen 拆层）
│   │   ├── game-art-pipeline/
│   │   ├── game-anim-pipeline/
│   │   ├── remove-background/
│   │   └── game-sfx-gen/
│   ├── 04-platform/                        # L4 平台适配、导出、日志、CDN 与存档活服（6）
│   │   ├── wechat-minigame-export/
│   │   ├── wechat-devtools-logs/
│   │   ├── taptap-minigame-adapt/
│   │   ├── minigame-cdn-subpkg/
│   │   ├── minigame-multiplatform-build/
│   │   └── minigame-save-liveops/          # 存档迁移、CloudBase、激励视频防重入
│   ├── 05-qa-ops/                          # L5 排错、交付自检与性能调优（3）
│   │   ├── systematic-debugging/           # 四阶段根因排错法
│   │   ├── game-qa-verification/           # 改后必 Build + 新鲜证据铁律
│   │   └── game-perf-memory/               # 首屏耗时、DrawCall、ASTC 显存与 GC
│   ├── 06-release/                         # L6 提审、上架与软著（1）
│   │   └── minigame-release-compliance/
│   └── 99-archive/                         # L9 废弃归档（1，不同步 Cursor）
│       └── gemini-image-gen/
├── schemas/                                # meta.json / evals.json Schema
├── templates/skill/                        # 新增 Skill 脚手架模板
├── scripts/skillctl.py                     # 统一治理 CLI（零外部依赖）
├── evolution/                              # backlog.json 演化池、changelog.md、audit-reports/
└── registry.json                           # 自动编译生成的全仓索引与关系图
```

## 3. 日常管理命令（`scripts/skillctl.py`）

```bash
cd /Users/huyi/dk_proj/dev-skill

# 全仓健康体检（lint + 漂移 + 预算哨兵 + 重建 registry + 路由回归 + 生成报告）
python3 scripts/skillctl.py doctor

# 新建 Skill 骨架
python3 scripts/skillctl.py new 02-engine/godot-2d --summary "Godot 4 2D 开发与导出"

# 模拟路由器
python3 scripts/skillctl.py route "TapTap 黑屏怎么根因排查" --project /Users/huyi/dk_proj/xiaochu2

# 实战踩坑一键入演化池（evolution/backlog.json）
python3 scripts/skillctl.py capture --layer 04-platform --skill taptap-minigame-adapt --priority P1 \
  --title "某机型 AudioContext 恢复异常" --reason "排查耗时超过 2 轮"

# 生成 With-Skill vs Baseline A/B 盲测评测卡
python3 scripts/skillctl.py eval-plan systematic-debugging

# 同步到 Cursor（支持按 Profile 精准挂载控制上下文预算：full / core / unity / pixi）
python3 scripts/skillctl.py sync --dry-run --profile full --include-rules
python3 scripts/skillctl.py sync --apply --profile full --include-rules
```

## 4. 秘钥安全约定

- 任何 API Key（`api_key.local`、`.env`、`sa.json` 等）严禁进入仓库（`.gitignore` + `lint` 双重拦截）。
- 本机秘钥存放在 `~/.config/dk-skills/<skill>/api_key.local` 或 `~/.config/vertex/config.json`。
