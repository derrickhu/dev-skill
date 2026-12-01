---
name: game-perf-memory
description: >-
  Diagnose and optimize minigame runtime performance and memory: startup time,
  FPS drops, DrawCall batching, sprite atlases, ASTC texture memory, WASM heap,
  and GC spikes. Use when a minigame lags, stutters, runs out of memory on
  mobile, or loads too slowly.
---

# 小游戏性能与内存调优

原则：**先测量、定瓶颈（启动 / CPU / GPU / 显存 / GC），再动最大头**；遵守 `rules/art-quality-over-package-size.mdc`，**不以降低贴图分辨率或删动画帧作为首要减负手段**。

## 1. 常见瓶颈与排查抓手

| 现象 | 优先排查方向 |
|---|---|
| **首屏加载慢** | 主包/首屏同步加载了非首屏资源；把关卡大图、非首发角色动画和 BGM 拆出首屏，改为按局异步加载 |
| **战斗中规律性掉帧（GC 尖刺）** | `Update`/ticker 中高频 `new` 对象、LINQ、闭包、每帧重建 `PIXI.Text` 或飘字节点 → 全部改对象池与节流更新 |
| **同屏单位多时 GPU/渲染瓶颈** | DrawCall 过高、未合批、透明大面积叠层（Overdraw）→ 合并图集（SpriteAtlas / Spritesheet）、减少每帧动态遮罩与滤镜 |
| **手机真机闪退 / 内存爆** | 纹理未压 ASTC、换局未卸载旧 AssetBundle / 未 `destroy` 废弃 BaseTexture → Unity 微信统一 ASTC 4x4 + 换局卸载 `ArtPack`；PixiJS 显式清理场景纹理 |
| **TapTap / 弱机黑屏或显存超限** | DPR 过高或 framebuffer 超长边 → 限制 DPR ≤ 2、framebuffer 最长边 ≤ 2560、关掉抗锯齿与模板缓冲 |

## 2. 调优验证闭环

1. 记录改动前基线（首屏耗时、同屏最大单位数下的 FPS、DrawCall 或内存占用）。
2. 每次只做一类可衡量优化（对象池 / 卸载时机 / 图集合批 / 首屏拆分）。
3. 跑完 `game-qa-verification` 确认构建和玩法无回归，并对比优化前后数据。
