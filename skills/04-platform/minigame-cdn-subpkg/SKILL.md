---
name: minigame-cdn-subpkg
description: >-
  Manage minigame initial package size, subpackages, Unity ArtCdn AssetBundles,
  and incremental CDN uploads without sacrificing art quality. Use when
  configuring subpackages, splitting first-package vs CDN assets, uploading
  StreamingAssets or image assets to CDN, or fixing 80051 size limit errors.
---

# 小游戏首包、分包与 CDN 治理

遵循红线 `rules/art-quality-over-package-size.mdc`：**美术质量优先，包体走分包与 CDN，绝不为了压首包降贴图分辨率、改粗压缩格式或删动画帧**。

## 1. 首包 vs 分包 vs CDN 切分原则

| 资源类型 | 存放位置 | 理由 |
|---|---|---|
| 启动画面、核心 UI、常用图标、短音效（SFX） | **首包 / 本地分包** | 短音效必须按下即响，走 CDN 易延迟或漏登记静音 |
| 角色逐帧动画、战场背景、大立绘、BGM | **CDN / ArtCdn** | 体积大、可按关卡/局次按需加载与卸载 |

## 2. 团结 / Unity 工程做法（以 `code_2` 为基准）

- 微信贴图统一 ASTC 4x4、原尺寸、质量 100（`Assets/Editor/ArtImporter.cs`）。
- 首包图放 `Assets/Resources/Art`；角色帧与战场背景放 `Assets/ArtCdn`，导出时 `ArtPacks.Build` 按角色打 AssetBundle 进 `StreamingAssets/art`，运行时 `ArtPack` 进战斗前装本局所需、换局卸不用。
- 导出后上传 CDN（**先 `--dry-run` 核对清单，用户未要求上传前不要直接传线上**）：

```bash
node tools/upload_cdn.mjs --dry-run
node tools/upload_cdn.mjs
```

- 汇报导出结果时必须写明：当前包体大小、是否走 CDN、发布前需上传 CDN 的目录。

## 3. PixiJS / TS 工程做法（以 `xiaochu2`、`game2D_huahua` 为基准）

- 构建时自动执行分包整理脚本（如 `scripts/organize-subpackages.mjs`）和 CDN 扫描/同步（`scripts/cdn_scan.mjs`）。
- 遇到微信上传 `80051 source size exceed max limit`：先查哪些大图/音频误进了主包，将其迁入分包或 CDN 清单，不要压缩画质凑数。
- 确认 CDN 清单（如 `.cdn_manifest.json`）在构建前已同步最新资产哈希，避免真机 404。
