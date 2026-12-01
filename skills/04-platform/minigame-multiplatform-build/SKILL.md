---
name: minigame-multiplatform-build
description: >-
  Build and package multi-platform minigames across WeChat, Douyin, TapTap,
  Kuaishou, and Huawei using isolated platform configs, compile-time flags, and
  version-stamped zips. Use when running platform-specific builds, adding a new
  minigame channel, or packaging release zips for TapTap/Douyin/WeChat.
---

# 小游戏多平台隔离构建与打包

适用于同时分发微信、抖音、TapTap、快手、华为等渠道的 TS/PixiJS 小游戏工程（参照 `xiaochu2/docs/04-多平台构建.md`、`game2D_huahua/package.json`）。

## 1. 标准目录隔离结构

```
<工程>/
├── platform/
│   ├── wechat/     # game.json, project.config.json
│   ├── douyin/     # game.json, project.config.json
│   ├── taptap/     # game.json, project.config.json
│   ├── kuaishou/
│   └── huawei/
├── build/          # 各端组装目录（开发者工具 / 打包工具只打开这里）
│   ├── wechat/
│   ├── douyin/
│   └── taptap/     # 产出 taptap-Vx.y.z.zip
└── scripts/
    ├── build-platform.mjs
    └── pack-taptap.mjs
```

## 2. 隔离原则

- **编译常量分流**：通过 `VITE_PLATFORM=wechat|douyin|taptap|...` 在编译期裁剪无关平台分支，避免抖音/TapTap 包混入微信专有代码。
- **存档与广告位隔离**：不同渠道在 `PlatformService` 中使用独立存档前缀和广告单元配置，禁止交叉污染。
- **不把构建产物入库**：`.bundle*`、`build/`、`*.zip` 必须写入 `.gitignore`。

## 3. 各端标准出包与自检顺序

1. **微信端**：`npm run build`（或 `npm run build:wechat`）→ 微信开发者工具打开 `minigame/` 或 `build/wechat/` → 跑 `wechat-devtools-logs` 核对 `boot-ok`。
2. **抖音端**：`npm run build:douyin` → 抖音开发者工具打开 `build/douyin/` 验证登录、存档与激励视频。
3. **TapTap 端**：`npm run build:taptap` + `npm run pack:taptap`（自动递增版本号、清老包、写包内版本水印）→ 产出 `build/taptap/taptap-Vx.y.z.zip` → 先用 Tap 扫码真机跑通 3 局再上传后台（适配规范见 `taptap-minigame-adapt`）。
4. **团结引擎多端**：微信导出走 `wechat-minigame-export` 影子工程流程；切平台前确保不杀运行中的 GUI 编辑器。
