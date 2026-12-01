# Pixi 小游戏踩坑速查（按主题）

新坑追加到对应主题顶部。完整案例可从各工程 `docs/` 与本机 `pixi-wechat-minigame` 回流。

## 启动 / 鸿蒙

| 现象 | 错 | 对 |
|---|---|---|
| 华为停在微信白底 | 假定 rAF 会回调；有 Intl；开 WebGL2；探测 OffscreenCanvas | 空 Intl + WebGL1+stencil + 多路 boot + 先 render 再业务 |
| iOS 建 Application 抛 readonly | 补丁写原生 gl / `contextAttributes` | WeakSet 重入；复制布尔；只给 android/ohos；包装 try/catch |
| 低端 Android 打开变慢 | 启动期多开 WebGL 探测 | 补丁打在主屏正式上下文，不要额外 createCanvas+getContext |

## 点击

| 现象 | 错 | 对 |
|---|---|---|
| 有触摸日志但全点不到 | 只靠 adapter fakeParent | 覆盖 `mapPositionToPoint`，rect=0 用逻辑屏 |
| 看得见点不动 | 父节点 `eventMode='none'` 想穿透 | 用 `passive` |
| 翻页连跳 / 托管弹回 | 裸 `pointertap` | 280ms 锁；关键钮用 `pointerdown` |
| 点空白没反应 | 全屏 static dim 盖住面板 | 该步不画暗区 + 0.001 捕获层 |

## 存档 / 广告 / 转发（摘要，细则见 `minigame-save-liveops`）

| 现象 | 错 | 对 |
|---|---|---|
| 清缓存又重走新手 | 完成态只写本地 step | 账号级 `tutorialCompleted` |
| 真机/模拟器进度分叉 | 空云档按权威清空本地 | 空档保留本地并标脏上行 |
| 多个激励位播同一个 | 未传 `multiton: true` | 微信 ≥2 位必须 multiton；抖音不要传 |
| 胶囊「不可转发」 | 上线后再加分享 | 首帧后立刻 showShareMenu + onShareAppMessage |
| 真机还能看到 GM | 用 `__DEV__` / `NODE_ENV` | 只认 `devtools`；入口/列表/残留局四层挡 |

## 加载 / 资源

| 现象 | 错 | 对 |
|---|---|---|
| Loading 卡 42% 无日志 | createImage 永不回调；CDN 打满并发 | 单图超时；并发约 4；经分放在首批发图后 |
| 开发者工具 BGM 无声 | InnerAudio 喂 `http://usr` | `wxfile://` 或 https |
| 列表滑动真机崩 | 每行 Graphics mask | 烘焙 RenderTexture |
| 抖音走了微信登录 | 先检测 `wx` | 先 `tt` 再 `wx` |
| DAU 双计 | `session_start` 在 setUserId 前 | 先绑 userId 再打 session_start |
