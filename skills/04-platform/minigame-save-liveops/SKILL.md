---
name: minigame-save-liveops
description: >-
  Implement resilient minigame persistence, versioned save migration,
  CloudBase cloud functions/database sync, rewarded ad guards, and leaderboard
  integration across WeChat, Douyin, and TapTap. Use when designing save
  schemas, fixing lost progress, integrating rewarded video ads, or wiring
  CloudBase backend functions.
---

# 小游戏存档安全、广告与活服接入（Save & LiveOps）

覆盖小游戏最容易出线上事故的三块：**本地/云存档丢失、激励视频重入刷奖励、多端平台隔离**。

## 1. 本地存档铁律（防丢、防坏、可迁移）

- **单键结构化 + 版本号**：存档顶层必须带 `schemaVersion`（整数）和 `updatedAt`（时间戳），使用按渠道隔离的存储键前缀（如 `wx_` / `dy_` / `tap_`），禁止多渠道复用同名键互相污染。
- **只存事实状态，不存派生数值**：存关卡进度、英雄等级、背包数量、时间戳；战力/属性等由公式实时重算，避免调表后旧存档数值错乱。
- **向后兼容迁移**：读档时走顺序迁移函数（`migrateV1ToV2 → migrateV2ToV3`），任何新增字段提供默认值，旧玩家升级版本零清空。
- **容错与节流写盘**：`JSON.parse` 外包 `try/catch`，坏档时保留一份原始备份键再回退默认档；高频变动（如金币）做防抖合并，关键节点（通关、抽卡、领奖、切后台 `onHide`）立刻落盘。

## 2. CloudBase 云能力与云存档（微信/Web）

- 云函数放工程 `cloudfunctions/`，与客户端逻辑解耦；敏感发奖、排行榜写入、防刷校验放服务端，不信任客户端直接传最终分数或货币增量。
- 涉及腾讯云开发（CloudBase）数据库、云函数部署或权限配置时，配合对应 CloudBase 专项技能执行前置检查。
- **云端冲突合并**：多端/重装拉取云存档时按 `updatedAt` 或更高主线进度明确定义合并策略，避免新设备空档覆盖老玩家云档（空档绝不主动覆写非空云档）。

## 3. 激励视频广告与防重入

- 激励广告统一收口在 `PlatformService`：必须加 `isAdShowing` 互斥锁防止连点弹出多个广告，播放期间静音 BGM/暂停战斗逻辑，关闭后恢复。
- **严格校验 `isEnded === true`** 才发放奖励；广告拉取失败或无填充时给友好提示（不卡死界面、不扣道具）。
- 真机发布前确认测试广告位已全部替换为线上正式位，且 GM 跳过广告开关仅在 `devtools` 生效。
