---
name: gamedev-router
description: >-
  Route game development tasks across the layered dev-skill system by detecting
  the target engine, platform, and task intent, then loading only the matching
  skills in priority order. Use when starting a cross-cutting game dev task,
  switching projects, or when unsure which specialized skill in dev-skill to
  apply.
---

# GameDev Router（分层技能总路由器）

当任务横跨多个工程、引擎或研发环节时，按「**识别工程指纹 → 判定主意图 → 组合加载最少必要 Skill**」执行，避免一次性塞入无关技能稀释上下文预算。

## 1. 工程指纹识别（引擎互斥，一次只选一个）

| 检测信号 | 目标引擎 | 加载引擎 Skill |
|---|---|---|
| `ProjectSettings/ProjectVersion.txt` 存在（如 `code_2`, `code_3`, `game2D_cat`, `black-rosa`） | 团结 / Unity 2022.3 LTS | `unity-tuanjie` |
| `package.json` 含 `pixi.js` / `vite`（如 `xiaochu2`, `game2D_huahua`, `code_1`） | PixiJS + TS + Vite 小游戏 | `pixijs-ts-minigame` |
| `project.godot` 存在 | Godot | 按需新建或补充引擎技能 |
| `asset_manager` / `game_art_pipeline` / `dev-skill` | 工具链 / 元治理 | 直接路由到对应领域 Skill |

## 2. 叠加层路由表（按需叠加，保持精简）

| 研发阶段 / 意图信号 | 加载 Skill |
|---|---|
| 复杂多文件需求、先定方案再写码、两阶段自审 | `plan-and-review` |
| 造 Skill、改 Skill、归档、同步 Cursor | `skill-author` |
| 踩坑沉淀、漂移体检、A/B 评测、自迭代演化 | `skill-evolver` |
| 竞品调研、榜单分析、爬高清参考视频、玩法拆解 | `game-research-ref` |
| 立项方案、系统策划、品类避坑参考（`references/`） | `game-design-doc` |
| 白盒原型快验、六层品质底线、运行包 Done Gate | `game-prototype-floors` |
| 数值公式、经济循环、养成曲线、自动化仿真 | `game-balance-economy` |
| 手机竖屏 9:16 视口标准、双相机 Pillarbox、居中 Phone 容器、防横屏遮挡 | `portrait-minigame-standard` |
| 2D 纸娃娃实时热换装骨骼、2-Bone IK 四肢屈伸、Foot-Lock 零滑步步态、爆发挥砍 | `paperdoll-2d-ik-rig` |
| 竖屏安全区、小游戏胶囊避让、uGUI/Pixi UI 规范、商业漫画 UI/TMP 字体精修、参考 UI 拆解 | `minigame-ui-ux` |
| 打击感、顿帧、震屏、受击反馈、对象池缓动 | `gameplay-feel-juice` |
| 生图、生 BGM、生视频、TTS 配音 | `vertex-media` |
| Colab GPU 远端部署、MiniMax-H3 音画视频、See-Through 拆层 PSD、BiRefNet / LivePortrait / Qwen-Image-Layered / UniRig | `colab-gpu-studio` |
| 宫格出图、切图、抠图、裁边；画面质感统一与冷暖分层、精灵表/分层地图/等距装修参考 | `game-art-pipeline` + `remove-background` |
| 角色逐帧走路/飞行动画、展示台队列 | `game-anim-pipeline` |
| 短音效（点击/受击/技能/拾取） | `game-sfx-gen` |
| Pixi 微信/鸿蒙真机、点不了、Loading、新手指引 | `pixijs-ts-minigame`（读其 `references/`） |
| 团结引擎微信导出（不关 GUI 编辑器；任意工程影子目录） | `wechat-minigame-export` |
| 微信开发者工具报错、80051、启动诊断日志 | `wechat-devtools-logs` |
| TapTap 真机黑屏、裸 JSC 适配、WeTest 准入 | `taptap-minigame-adapt` |
| 首包超限、分包、ArtCdn 图包、CDN 上传与构建前 dry-run | `minigame-cdn-subpkg` |
| 微信/抖音/TapTap/快手/华为多端打包与渠道差异 | `minigame-multiplatform-build` |
| 本地/云存档迁移、CloudBase、激励视频 multiton、转发、GM | `minigame-save-liveops` |
| 疑难 Bug、黑屏/闪退/状态异常四阶段根因排错 | `systematic-debugging` |
| 构建验证、无头编译、单测、交付前新鲜证据自检 | `game-qa-verification` |
| 掉帧、卡顿、内存爆、DrawCall、图集优化 | `game-perf-memory` |
| 提审清单、TapTap 商店状态上线、软著材料 | `minigame-release-compliance` |

## 3. 加载顺序与上下文预算控制

1. **红线层优先**：`dev-skill/rules/*.mdc` 始终生效。
2. **组合顺序**：先规划/排错纪律（如需）→ 引擎（互斥选 1）→ 领域/美术/平台（按需叠加）→ 质检验收。
3. **上下文防膨胀原则**：不死守固定数量上限；同类细分知识优先合并或下沉到既有 Skill 的 `references/` 防止重复膨胀，确属独立领域时可直接新增顶层 Skill，并可通过 `skillctl.py sync --profile unity|pixi|core` 按当前主力栈精准挂载。
4. **命令行验证路由**：

```bash
python3 /Users/huyi/dk_proj/dev-skill/scripts/skillctl.py route "<用户需求>" --project /Users/huyi/dk_proj/<工程>
```
