---
name: game-qa-verification
description: >-
  Run end-to-end verification after any game code, asset, or config change:
  project build, TypeScript typecheck, Vitest/Unity tests, headless compile
  check, and minigame simulator/log inspection. Use before reporting any game
  implementation task as complete.
---

# 游戏开发交付自检与验证闭环

对应红线 `rules/build-after-change.mdc`：改完源码、资源或构建配置，**必须在本轮对话内实际跑完验证并确认 exit code 0**，不得留下 broken 产物，也不得只口头提醒用户自行 build。

## 按工程类型的必跑验证矩阵

| 工程类型 | 必跑命令 | 额外校验（按改动类型） |
|---|---|---|
| **PixiJS / TS 小游戏**（`xiaochu2`, `game2D_huahua`, `code_1` 等） | `npm run build` | 改公式/战斗/存档 → `npm test`；改类型/模块拆分 → `npm run typecheck` |
| **团结 / Unity 工程**（`code_2`, `code_3`, `game2D_cat` 等） | 团结无头编检查 `error CS`；需出包则走 `wechat-minigame-export`（影子目录，绝不关 GUI） | 改战斗/数值 → 跑工程内 Tests 或验证脚本 |
| **Python / Flask 工具**（`asset_manager`, `game_art_pipeline`, `dev-skill`） | 语法检查 + 重载常驻服务（如 launchd）+ HTTP/CLI 冒烟测试 | 涉及 UI → 用浏览器实测交互与截图 |

## 交付前五步检查

```
- [ ] 1. 构建/编译 exit code 0（无 error CS、无 TS/Vite 报错）
- [ ] 2. 核心逻辑改动已跑单测或冒烟验证
- [ ] 3. 微信小游戏如已编译进模拟器，跑 wechat-devtools-logs 核对无新报错且有 boot-ok
- [ ] 4. 排查用的临时调试文件（如临时脚本、/tmp 抽帧）已清理，无未清理的调试垃圾留在工程内
- [ ] 5. 未经用户明确要求，绝不主动 git commit / push，也不上传线上 CDN
```

## 汇报口径

- 明确写出实际跑了哪些命令、结果是什么。
- 涉及微信/多端出包时，同步汇报产物路径、包体大小、是否走 CDN 以及需上传 CDN 的目录。
- 若存在跳过的验证项（例如纯阅读解释或项目无 build 脚本），明确说明跳过原因。
