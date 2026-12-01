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

当任务横跨多个工程、引擎或研发环节时，按「**识别工程指纹 → 判定主意图 → 组合加载最少必要 Skill**」执行，避免一次性塞入无关技能消耗上下文。

## 1. 工程指纹识别（引擎互斥，一次只选一个）

| 检测信号 | 目标引擎 | 加载引擎 Skill |
|---|---|---|
| `ProjectSettings/ProjectVersion.txt` 存在（如 `code_2`, `code_3`, `game2D_cat`, `black-rosa`） | 团结 / Unity 2022.3 LTS | `unity-tuanjie` |
| `package.json` 含 `pixi.js` / `vite`（如 `xiaochu2`, `game2D_huahua`, `code_1`） | PixiJS + TS + Vite 小游戏 | `pixijs-ts-minigame` |
| `project.godot` 存在 | Godot | 按需新建或补充引擎技能 |
| `asset_manager` / `game_art_pipeline` / `dev-skill` | 工具链 / 元治理 | 直接路由到对应领域 Skill |

## 2. 叠加层路由表（可多选，按需叠加）

| 研发阶段 / 意图信号 | 加载 Skill |
|---|---|
| 造 Skill、改 Skill、归档、同步 Cursor | `skill-author` |
| 踩坑沉淀、漂移体检、触发评测、自迭代演化 | `skill-evolver` |
| 竞品调研、榜单分析、爬高清参考视频、玩法拆解 | `game-research-ref` |
| 立项方案、系统策划、数值外围文档、`docs/` 整理 | `game-design-doc` |
| 数值公式、经济循环、养成曲线、自动化仿真 | `game-balance-economy` |
| 打击感、顿帧、震屏、受击反馈、对象池缓动 | `gameplay-feel-juice` |
| 生图、生 BGM、生视频、TTS 配音 | `vertex-media` |
| 宫格出图、切图、抠图、裁边交付整套美术资产 | `game-art-pipeline` + `remove-background` |
| 角色逐帧走路/飞行动画、展示台队列 | `game-anim-pipeline` |
| 短音效（点击/受击/技能/拾取） | `game-sfx-gen` |
| 团结引擎微信导出（不关 GUI 编辑器） | `wechat-minigame-export` |
| 微信开发者工具报错、80051、启动诊断日志 | `wechat-devtools-logs` |
| TapTap 真机黑屏、裸 JSC 适配、WeTest 准入 | `taptap-minigame-adapt` |
| 首包超限、分包、ArtCdn 图包、CDN 上传 | `minigame-cdn-subpkg` |
| 微信/抖音/TapTap/快手/华为多端打包 | `minigame-multiplatform-build` |
| 构建验证、无头编译、单测、交付自检 | `game-qa-verification` |
| 掉帧、卡顿、内存爆、DrawCall、图集优化 | `game-perf-memory` |
| 提审清单、TapTap 商店状态上线、软著材料 | `minigame-release-compliance` |

## 3. 加载顺序与约束

1. **红线层优先**：`dev-skill/rules/*.mdc` 始终有效（改后必 Build、美术质量优先、文档放对应工程 `docs/`、Vertex 走 Clash 7897）。
2. **先引擎、后领域、再平台、最后质检**：例如「给 `xiaochu2` 修 TapTap 黑屏并出包」→ `pixijs-ts-minigame` + `taptap-minigame-adapt` + `minigame-multiplatform-build` + `game-qa-verification`。
3. **快速验证路由**：可运行命令行核对匹配结果：

```bash
python3 /Users/huyi/dk_proj/dev-skill/scripts/skillctl.py route "<用户需求>" --project /Users/huyi/dk_proj/<工程>
```
