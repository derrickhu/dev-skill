# 云存档竞态、激励广告、转发与 GM

参考：`jiancai-rosa` PersistService / CloudSyncManager、`game2D_huahua` PlatformService、`srpg-rosa` AdManager。

## 1. 身份与集合

- `userId`：`wx:{openid}` / `dy:{openid}` / `anon:{uuid}`。**平台存档不互通**。
- 平台检测：**先 `tt` 再 `wx`**（抖音注入了 wx 兼容层）。
- Token、anonId、音量：**只本地**，不进云同步 allowlist。
- 上线前建齐集合：`${GAME_KEY}_playerData`、`${GAME_KEY}_wxSessions`（抖音另加 tt 集合），`userId` 唯一索引。
- **`wxSessions` 缺表**：login 里 session 写入失败只 warn，照样发 JWT；不要把整个 `/login` 判失败导致 `userId=none`、清缓存重走新手。缺表时云函数可 `createCollection` 再重试。

## 2. 启动顺序

```
prewarm() → awaitStartupSync(建议 ≥6s)
  → SaveManager.load()
  → 订阅云覆盖事件
  → 预加载 → 进场景
```

- 登录可与 splash 并行，但 **`awaitStartupSync` 必须在读档进场景之前**。
- 启动超时 / 拉云失败 → `cacheOnly`：**禁止上行**。不要把 `defaultSave()` 空档推上去盖云端。
- 若第一场景可能开新手：`cacheOnly` 时先 hold，权威档晚到再 hydrate。
- 经分 `wx.request` 不要和 CDN 首批发图叠在同一窗口。

## 3. 空云档与冲突

- 云端无文档 / payload 为空：**保留本地并 `scheduleSync`**（对齐花花 `_keepLocalWhenRemoteEmpty`）。不要按「云端权威」清空本地——真机与开发者工具各有一份 storage，一端还没推上去时清另一端会永久分叉。
- 账号已 `tutorialCompleted` 时更要留本地、标脏待上行。
- push 带 `updatedAt` + `baseRemoteUpdatedAt`；服务端拒旧缓存回写（409 STALE_UPDATE）→ 下行覆盖。空档 STALE 也不要用空档覆盖本地。
- 账号级布尔（新手完成、付费解锁）**只增不减**，不要只埋在 JSON 大档里。
- **onHide**：`SaveManager.flush()` + `CloudSyncManager.flushNow('hide')`。

## 4. 激励视频

- 统一收口 `PlatformService` / Ad 服务：`isAdShowing` 互斥锁；播放期间静音 BGM / 暂停战斗；关闭后恢复。
- **严格校验 `isEnded === true`** 才发奖；无填充时友好提示，不卡死、不扣道具。
- **微信多广告位铁律**：默认全局单例。两个以上 `adUnitId` 必须：

```js
wx.createRewardedVideoAd({ adUnitId, multiton: true })
```

再按 `adUnitId` 缓存实例。漏了永远播第一次创建的那个位，后台消耗也对不上。
- **抖音不要传 `multiton`**（部分基础库 create 会失败）。
- 同一时刻仍只允许一条在播。
- 真机发布前测试广告位全部换成正式位；GM 跳过广告仅 `devtools` 生效。

## 5. 启动即开转发

首帧 `renderer.render` 之后立刻：

1. `wx.showShareMenu({ withShareTicket: true, menus: ['shareAppMessage', 'shareTimeline'] })`
2. `wx.onShareAppMessage(() => ({ title, imageUrl, query }))`
3. `wx.onShareTimeline` 同样挂上（鸿蒙开屏阶段调会崩，所以必须在首帧之后，但不能拖到功能做完）

转发图必须**随包**（如 `images/share/`），点胶囊时 CDN 来不及。微信常用 5:4。不调的话胶囊菜单灰掉写「当前页面不可转发」。

## 6. GM 四层真机封锁

只认微信开发者工具：`environment === 'devtools'`（或工程封装的 `isGmTools`）。**禁止**用 `__DEV__` / `NODE_ENV` / `GameGlobal.__dev`——真机预览、体验版打包后这些经常仍是 dev。

四层齐挡：

1. 按钮不渲染
2. 入口函数直接 return
3. 章节/列表不接试炼等 GM 项
4. 真机启动清掉模拟器留下的沙盒残留局

## 7. 经分

`session_start` 必须在 `setAnalyticsUserId` 之后，否则 DAU 双计。
