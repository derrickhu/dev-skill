---
name: unity-tuanjie
description: >-
  Develop, structure, compile-check, and manage assets for Tuanjie/Unity 2022.3
  LTS minigame projects (such as code_2, code_3, game2D_cat, black-rosa,
  srpg-rosa). Use when writing Unity C# scripts, uGUI/Sprite code, ArtImporter
  rules, ArtCdn AssetBundles, Editor tools, or running Tuanjie batchmode checks.
---

# 团结 / Unity 2022.3 LTS 小游戏开发规范

适用于 `code_2`、`code_3`、`game2D_cat`、`black-rosa`、`mori-rosa`、`srpg-rosa` 等团结引擎工程（`ProjectSettings/ProjectVersion.txt` 为 `2022.3.62t*`）。

## 1. 工程与资源分层约定

- **首包资源**放 `Assets/Resources/Art`：UI、图标、特效、角色立绘、局外背景。
- **大图与逐帧动画**放 `Assets/ArtCdn`：角色走路/飞行逐帧、战场背景，导出时按角色打成 AssetBundle 进 `StreamingAssets/art`，运行时按局装卸，**严禁为压首包降低贴图分辨率或改 6x6/8x8 压缩**（微信端一律 ASTC 4x4 原尺寸质量 100，见 `Assets/Editor/ArtImporter.cs`）。
- **C# 与 `.meta` 纪律**：移动/重命名文件必须连带 `.meta` 一起操作，绝不手写重复 GUID。
- **代码分层**：战斗核心逻辑尽量与 MonoBehaviour/uGUI 视图解耦，纯规则和公式可在 `Assets/Tests` 独立跑测。

## 2. 编译检查与编辑器共存铁律

- **绝对禁止关闭/kill 用户正在打开的团结 GUI 编辑器**。
- GUI 未打开该工程时，可直接无头编检并查 `error CS`：

```bash
/Applications/Tuanjie/Tuanjie.app/Contents/MacOS/Tuanjie \
  -batchmode -nographics -quit \
  -projectPath /Users/huyi/dk_proj/<工程名> \
  -logFile /tmp/tuanjie_check.log
rg "error CS|Compilation failed" /tmp/tuanjie_check.log
```

- 若日志出现 `another Tuanjie instance is running with this project open`：
  - **纯编译检查**：优先用影子目录同步校验，或配合 Unity MCP（如工程已接 `McpAutoConnect.cs`）触发刷新并读编辑器日志。
  - **导出微信小游戏**：严格走 `wechat-minigame-export` 技能的影子目录流程（`rsync` 到 `/tmp/<工程>_shots/` 后 batchmode 导出再拷回 `wechat-minigame/`）。

## 3. 性能与 WebGL/WASM 红线

- 战斗 `Update` 中禁止高频 `new`、LINQ、字符串拼接和 `GameObject.Find`，高频特效/弹幕/飘字统一走对象池。
- 避免同步阻塞主线程；CDN 图包和音频按需异步加载并在换局时及时卸载无用 AssetBundle。
- 改完 C# / Editor 脚本后，必须确认编检无 `error CS` 且按需跑完导出/测试再汇报完成。
