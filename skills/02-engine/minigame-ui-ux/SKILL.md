---
name: minigame-ui-ux
description: >-
  Design and implement mobile minigame HUD, menus, and layouts across Unity
  uGUI and PixiJS: portrait safe areas, WeChat/Douyin capsule button avoidance,
  touch targets, visual hierarchy, and event-driven HUD updates. Use when
  building or fixing game UI panels, HUD scaling, or layout overlap issues.
---

# 小游戏 UI/UX 与安全区规范（uGUI & PixiJS 通用）

面向竖屏（为主）与横屏小游戏，先确认目标工程 UI 框架（团结/Unity 默认 **uGUI Canvas**；TS/Web 工程默认 **PixiJS Container/Layout**），不在未确认时混用 UI Toolkit 或 DOM 叠加。

## 1. 移动端与小游戏安全区硬规则

- **顶栏双避让**：
  - 顶部留出系统刘海/状态栏安全区（`safeArea.top`）。
  - **右上角必须避让微信/抖音小游戏胶囊按钮**（`getMenuButtonBoundingClientRect()`）：暂停、设置、音量、货币栏不得被胶囊遮挡，必要时放左上或胶囊下方行。
- **底部避让**：预留 Home Indicator 安全区（约 24–34pt），主操作按钮与底部 Tab 栏不贴底边。
- **分辨率适配**：以设计基准（如 `750×1334` 或 `1080×1920`）按宽/高自适应缩放，兼容超长屏（20:9 / 21:9）和偏方屏（折叠屏/iPad）不裁切核心操作区。
- **触控热区**：所有可点击图标视觉可小，但响应热区至少 **44×44pt（约 88×88px @2x）**，相邻按钮留足防误触间距。

## 2. 信息层级与事件驱动

- **一屏信息上限**：局内 HUD 只保留决策必需项（进度/波次、资源、核心技能/道具、暂停），次级说明收进弹窗。
- **事件驱动刷新**：数值（金币、血量、冷却）变化时通过事件/脏标记更新 UI，**严禁每帧重建 `Text` 或全量刷新布局**。
- **统一视觉组件**：星级、属性图标、通用弹窗底板、按钮状态（按下缩放 `0.94` + 置灰不可点态）全工程复用同一套工厂函数或 Prefab，不在各界面各画一套。

## 3. 双引擎避坑

- **Unity uGUI**：非交互装饰与文本关闭 `Raycast Target`；动静分离 Canvas（高频跳动血条/飘字与静态背景分 Canvas，避免整屏 Rebuild）。
- **PixiJS**：TapTap 端文字光栅遵守 `taptap-minigame-adapt`（单块真实画布 + 像素上传）；弹窗打开时统一拦截底层棋盘/战场指针穿透。
