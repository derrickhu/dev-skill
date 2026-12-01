---
name: game-qa-verification
description: >-
  Enforce verification-before-completion after any game code, asset, or config
  change: run project builds, TypeScript typecheck, Vitest/Unity tests,
  headless compile checks, and minigame simulator/log inspection, never
  claiming success without fresh command output. Use before reporting any game
  implementation task as complete.
---

# 游戏开发交付自检与验证闭环（Verification Before Completion）

对应红线 `rules/build-after-change.mdc` 与 `verification-before-completion` 铁律：**没有本轮刚刚执行并看到 exit code 0 的新鲜命令输出，严禁宣称「已完成 / 已修复 / 构建通过」**。

## 1. 按工程类型的必跑验证矩阵

| 工程类型 | 必跑命令 | 额外校验（按改动类型） |
|---|---|---|
| **PixiJS / TS 小游戏**（`xiaochu2`, `game2D_huahua`, `code_1` 等） | `npm run build` | 改公式/战斗/存档 → `npm test`；改类型/模块拆分 → `npm run typecheck` |
| **团结 / Unity 工程**（`code_2`, `code_3`, `game2D_cat` 等） | 团结无头编检查 `error CS`；需出包走 `wechat-minigame-export`（影子目录，绝不关 GUI） | 改战斗/数值 → 跑工程内 Tests 或仿真脚本 |
| **Python / Flask 工具**（`asset_manager`, `game_art_pipeline`, `dev-skill`） | 语法/CLI 检查 + 重载常驻服务 + 冒烟测试 | 涉及 UI → 浏览器实测交互与截图 |

## 2. 交付前五步检查

```
- [ ] 1. 构建/编译在本轮最新改动之后重跑且 exit code 0（改动前跑的不算数）
- [ ] 2. 核心逻辑改动已跑单测或冒烟验证；未通过则转 systematic-debugging 根因定位
- [ ] 3. 微信小游戏如已编译进模拟器，跑 wechat-devtools-logs 核对时间戳与 boot-ok
- [ ] 4. 排查用的临时调试文件（脚本、/tmp 抽帧等）已清理，不留垃圾在工程内
- [ ] 5. 未经用户明确要求，绝不主动 git commit / push，也不上传线上 CDN
```

## 3. 汇报口径

- 明确写出本轮实际跑了哪些命令和关键输出，不得含糊说“应该没问题”。
- 涉及微信/多端出包时，同步汇报产物路径、包体大小、是否走 CDN 以及需上传 CDN 的目录。
- 若存在跳过的验证项（如纯阅读解释或项目无 build 脚本），明确说明跳过原因。
