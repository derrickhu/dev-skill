---
name: pixijs-ts-minigame
description: >-
  Develop, refactor, test, and build PixiJS + TypeScript + Vite minigame
  projects (such as xiaochu2, game2D_huahua, code_1, caizhu-rosa,
  jiancai-rosa). Use when writing PixiJS scenes/UI/battle code, enforcing
  module decoupling, fixing TypeScript types, or running Vite builds and Vitest.
---

# PixiJS + TypeScript + Vite 小游戏开发规范

适用于 `xiaochu2`、`game2D_huahua`、`code_1`、`caizhu-rosa`、`jiancai-rosa`、`game2D_duanju`、`hot-pot` 等基于 TypeScript + Vite + PixiJS（含 `@pixi/unsafe-eval`）的多端小游戏工程。

## 1. 架构分层与职责解耦

- **职责分离**：视图渲染（`src/scenes/`、`src/ui/`）、输入与平台适配（`src/core/PlatformService.ts`）、纯数值与配置（`src/balance/`）、战斗逻辑与存档分开维护，不把所有状态塞进巨型 Scene。
- **体量信号（非机械红线）**：单文件 ~400 行、单函数 ~80 行、实例字段 >15 个时审视是否存在多职责；拆分必须落在语义职责边界上（如 `BattleHud`、`BattleFx`），**严禁**按行数机械切成 `Part1/Part2` 或用 `@ts-nocheck` / `any` 换取拆分。
- **纯数据表豁免**：`src/balance/*` 保持纯数据与纯工厂，无复杂状态逻辑时可在文件头标 `// @size-exempt`。
- **小游戏宿主兼容**：
  - 必须通过 `@pixi/unsafe-eval` 避开微信/TapTap 禁止 `eval`/`new Function` 的限制。
  - 平台分支走编译常量 `VITE_PLATFORM`（如 `wechat`、`douyin`、`taptap`）与 `PlatformService` 封装，不在业务层散落平台判断。

## 2. 渲染与生命周期避坑

- 所有 `Container` / `Sprite` / `Text` 销毁时显式清理监听与纹理引用，防止多次重开战斗后显存泄漏。
- 避免每帧新建 `PIXI.Text` 或高频改文本样式（触发 canvas 重绘与纹理上传）；倒计时/血量优先节流更新或位图/缓存方案。
- 若工程目标包含 TapTap Android，渲染与图片/文字加载必须遵守 `taptap-minigame-adapt`（`render()` try/catch 保护、单块文字光栅画布、绝不覆写宿主 `Image.onload` setter）。

## 3. 改后必验闭环（对齐 `rules/build-after-change.mdc`）

改动任何源码、资源或配置后，在本轮内执行对应校验直至 exit code 0：

```bash
npm run build        # 必跑，产出 minigame/game-bundle.js 与分包
npm run typecheck    # 涉及类型、接口或模块拆分时必跑
npm test             # 涉及公式、存档、战斗或消除逻辑时必跑（Vitest）
```

微信端验证后若模拟器异常，立刻用 `wechat-devtools-logs` 读取本机诊断日志。
