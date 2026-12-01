# Skill 研发体系演进日志

## 2026-12-01 — v1.3.0 沉淀竖屏视口标准与 2D 纸娃娃 IK 骨骼动作体系

- **新增 `02-engine/portrait-minigame-standard`**：沉淀 9:16 / 1080×1920 竖屏标准底座（双相机清屏 + Pillarbox + 居中 `Phone` 容器 + 三分辨率实机验收）。
- **新增 `02-engine/paperdoll-2d-ik-rig`**：沉淀自 `code_4`（《暗影锻锋》）的 Spine 级 2D 换装纸娃娃工程标准（6 段解剖无缝衔接、2-Bone Analytical IK 四肢屈伸、物理 Foot-Lock 零滑步接地步态、3/4 朝右肩后扛剑与手剑一体层级切换、四拍爆发挥砍、以及连续 8 帧+2.5 倍特写质检 SOP）。
- 同步更新 `gamedev-router` 意图表与 `registry.json`，路由回归 100%。

## 2026-12-01 — v1.2.0 回流本机实战经验增强现有 Skill（A 类）

不新增顶层 Skill，全部下沉到既有 Skill 的 `references/` 并升级 SKILL/meta/evals：

- **`pixijs-ts-minigame`**：微信/鸿蒙真机运行时、Tutorial 三件套、踩坑速查。
- **`minigame-save-liveops`**：云存档竞态、`multiton` 激励广告、启动转发、GM 四层封锁。
- **`minigame-ui-ux`**：胶囊/安全区真机细则、UI 案例拆解方法。
- **`game-art-pipeline` / `remove-background`**：提示词三条硬经验、精灵表 QC、分层地图、等距装修、抠图选型红线。
- **`unity-tuanjie` / `wechat-minigame-export`**：微信工程前置清单、`-buildTarget`、任意工程参数化影子导出。
- **`minigame-multiplatform-build` / `minigame-cdn-subpkg`**：先 tt 后 wx、抖音差异、CDN dry-run 与 Hook 模板。
- **`game-balance-economy`**：日产出预算与 `[balance]` 调参检查清单。
- 同步更新 `gamedev-router` 意图表；`EV-004`（导出泛化）在参数化参考中落地。

## 2026-12-01 — v1.1.0 融合业界顶级研发 Skill（superpowers / Unity 官方 / awesome-gamedev / skill-creator）

- **补齐工程纪律层**（融合 `obra/superpowers`）：
  - 新增 `00-meta/plan-and-review`：复杂需求轻量拆解计划 + 两阶段自审（Spec Compliance → Code Quality）。
  - 新增 `05-qa-ops/systematic-debugging`：四阶段根因排错法，禁止盲改碰运气。
  - 强化 `05-qa-ops/game-qa-verification`：引入「未见本轮新鲜命令输出严禁宣称通过」铁律。
- **补齐原型与品质底线**（融合 Unity 官方 `craft-game-floors` + `prototype-fast`）：
  - 新增 `01-design/game-prototype-floors`：单问题白盒原型 + F1–F6 品质底线与运行包 Done Gate。
- **补齐小游戏高频通用系统与主力品类模板**：
  - 新增 `02-engine/minigame-ui-ux`（竖屏安全区、微信/抖音胶囊避让、uGUI/Pixi 双端 UI 规范）。
  - 新增 `04-platform/minigame-save-liveops`（版本化存档迁移、CloudBase、激励视频互斥与防刷）。
  - 在 `01-design/game-design-doc/references/` 下沉两份品类避坑模板（塔防肉鸽、消除/二合），控制顶层 Skill 噪音。
- **升级自迭代引擎与 Context Budget 控制**（`scripts/skillctl.py`）：
  - `sync` 新增 `--profile full|core|unity|pixi`，支持按当前主力引擎/场景精准挂载，自动卸载非当前 profile 的旧软链。
  - `lint` 增加 Context Budget 哨兵（顶层活跃同步 Skill > 28 时告警提醒下沉 `references/` 或切 Profile）。
  - 新增 `eval-plan <skill-id>`：一键生成 With-Skill vs Baseline A/B 盲测评测卡与 assertions 打分表。
  - 新增 `capture`：一键将实战踩坑沉淀写入 `evolution/backlog.json`。

## 2026-12-01 — v1.0.0 体系建库与全量纳管

- 建立 7 层分目录体系（`00-meta` → `06-release` + `99-archive`）与 `rules/` 红线层。
- 纳管本机全部 8 个现有 Skill 与 4 条全局 Rules，其中 `gemini-image-gen` 归档至 `99-archive`。
- 修复 `game-art-pipeline` 生图优先级漂移与 `game-sfx-gen` 秘钥隔离读取。
- 落地确定性治理 CLI `scripts/skillctl.py`（`lint` / `build-registry` / `route` / `test-routing` / `new` / `sync` / `doctor`）。
