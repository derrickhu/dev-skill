---
name: wechat-minigame-export
description: >-
  Export the 宋江别慌张 (code_2) WeChat minigame without closing the open Tuanjie
  editor. Use when the user says 导出微信, 打微信包, 微信小游戏导出, or asks to run
  WxMiniGame.Export. Never kill or quit the GUI editor.
---

# 微信小游戏导出（编辑器不用关）

团结 GUI 编辑器开着 `code_2` 时照样导出。不要 `kill`、不要 SIGTERM、不要让编辑器退出，也不要叫用户先关编辑器。

同一工程不能再开第二个团结进程，日志会是 `another Tuanjie instance is running with this project open`。正确做法是把工程同步到影子目录，在影子工程里 batchmode 导出，再把 `wechat-minigame` 拷回原工程。

## 步骤

1. 确认 GUI 编辑器进程还在（命令行里带 `-projectpath /Users/huyi/dk_proj/code_2` 且没有 `-batchmode`）。不要动它。
2. 同步到影子工程。不覆盖影子里已编译的 `Library`：

```bash
rsync -a --delete \
  --exclude='Library' --exclude='Temp' --exclude='Build' \
  --exclude='wechat-minigame' --exclude='Logs' --exclude='.git' \
  /Users/huyi/dk_proj/code_2/ /tmp/c2_shots/
rm -f /tmp/c2_shots/Library/*-lock /tmp/c2_shots/Temp/UnityLockfile
```

3. 在影子工程导出（首次编 WASM 常常要十几分钟）：

```bash
/Applications/Tuanjie/Tuanjie.app/Contents/MacOS/Tuanjie \
  -batchmode -nographics -quit \
  -projectPath /tmp/c2_shots \
  -executeMethod Liangshan.EditorTools.WxMiniGame.Export \
  -logFile /tmp/c2_wx.log
```

4. 成功（exit code 0，且日志有 `转换结果：SUCCEED`）后，把包拷回原工程：

```bash
rsync -a --delete /tmp/c2_shots/wechat-minigame/ /Users/huyi/dk_proj/code_2/wechat-minigame/
```

5. 导出后必须上传 CDN，否则开发者工具预览必挂。在 `code_2` 目录先看清单再传：

```bash
node tools/upload_cdn.mjs --dry-run
node tools/upload_cdn.mjs
```

同一条命令传两类文件：

- 首包 `wechat-minigame/webgl/{md5}.webgl.data.unityweb.bin.txt` → `biehuang/{md5}.webgl.data.unityweb.bin.txt`。`game.js` 的 `DATA_CDN` 拼的就是这个文件名。每次导出 md5 都会变，旧文件留在 CDN 上也没用。
- 图包与曲子 `wechat-minigame/webgl/StreamingAssets` → `biehuang/StreamingAssets`。

开发者工具出现 `下载资源包失败 statusCode=404`、`loadType=cdn`、`start game fail`、`wasm-preloadAssets`，就是新的首包 data 文件没传上去，游戏连启动都进不去。这和「角色、战场背景出不来」不是同一件事，后者才是 StreamingAssets 图包没传。

## 不要做的事

- 不要对 GUI 编辑器发 `kill`。batchmode 的 `-quit` 只退出影子工程那条进程。
- 不要因为编辑器开着就回复「导出未跑」。
- 包体超限只在汇报里说明，不当成导出失败，也不要为此降贴图。
- 开发者工具报错时用 `wechat-devtools-logs` 读本机日志。

产物给用户的路径是 `/Users/huyi/dk_proj/code_2/wechat-minigame/minigame/`。
