---
name: game-art-pipeline
description: >-
  End-to-end game art asset pipeline: design prompts, generate images with
  Vertex AI (vertex-media), split grids, remove backgrounds, crop/trim, and
  deliver final assets. Use when the user asks to generate game art, character
  sprites, item icons, UI assets, or batch image asset production for games.
---

# Game Art Pipeline（端到端游戏美术资产管线）

端到端出图闭环：**Prompt 设计 → Vertex AI 生图 → 宫格切图 → 批量抠图 → 裁剪留边 → 交付工程**。

## 目录约定

Prompt 留在**游戏工程源码仓**；过程图与成品图统一存**美术资产仓**：

```
{WORKSPACE}/docs/prompt/                      # Prompt 文本（工程内）

/Users/huyi/dk_proj/game_assets/{PROJECT}/assets/
├── raw/                                      # 原始生成图
├── split/                                    # 切格单图
├── nobg/                                     # 透明底 PNG
└── final/                                    # 裁边成品，可直接进工程
```

- 美术资产仓：`/Users/huyi/dk_proj/game_assets`（Git LFS，勿用旧路径）
- 最终交付位置遵循工程结构（如 Unity `Assets/Resources/Art` / `Assets/ArtCdn`，PixiJS `minigame/images/`）
- 美术质量优先，不得为压首包降低分辨率或删帧，大图走 CDN（见 `rules/art-quality-over-package-size.mdc`）

## 执行步骤

### Step 1: 设计 Prompt 并存档

1. 先检查当前工程 `docs/` 的美术风格规范或已有参考图。
2. 编写结构化 Prompt：宫格布局（如 `3 columns x 2 rows, 6 panels`）、统一风格、逐格主体描述。
3. **强制加否定词**：`NO TEXT, no labels, no captions, no writing anywhere in the image`。
4. 使用参考图时明确写出：只借鉴构图/光影/风格，不抄参考图文字。
5. 保存到 `{WORKSPACE}/docs/prompt/{task_name}_prompt.txt`。

### Step 2: 生图（Vertex AI 优先）

生图一律优先调用 `vertex-media`（模型按其决策表选，微信小游戏日常用 `gemini-2.5-flash-image`，同角色多张保一致用 `gemini-3-pro-image`，含可读字宣传图用 `gemini-nano-banana-2.1`）。

```bash
# 生成前先确认可用模型
python3 ~/.cursor/skills/vertex-media/scripts/list_media.py image

# 常规生图
python3 ~/.cursor/skills/vertex-media/scripts/generate.py image \
  --prompt-file {WORKSPACE}/docs/prompt/{task_name}_prompt.txt \
  --output {ASSETS}/raw/{task_name}.png \
  --model gemini-2.5-flash-image \
  --aspect-ratio 3:4

# 带参考图
python3 ~/.cursor/skills/vertex-media/scripts/generate.py image \
  --prompt-file {WORKSPACE}/docs/prompt/{task_name}_prompt.txt \
  --image {REFERENCE_IMAGE} \
  --output {ASSETS}/raw/{task_name}.png \
  --model gemini-3-pro-image \
  --aspect-ratio 16:9
```

- 比例参考：`1:1` 图标/方形宫格，`3:4` 竖版宫格，`4:3` 横版宫格，`9:16` 竖版背景。
- 仅当 Vertex 因代理或配额重试后仍失败时，才回退 Cursor 内置 `GenerateImage`；禁止回退已归档的 `gemini-image-gen`。

### Step 3: 宫格切图

```bash
python3 ~/.cursor/skills/game-art-pipeline/scripts/split_grid.py \
  {ASSETS}/raw/{task_name}.png {COLS} {ROWS} \
  -o {ASSETS}/split/ \
  --names name1,name2,name3,...
```

- `--pick 0,2,4,5`：只取指定索引格子（应对 AI 多生成重复格的情况）
- `--margin 4`：裁去网格边框（默认 4px）

### Step 4: 批量抠图

调用 `remove-background`（强制 CPU 多线程，禁止 CoreML）：

```bash
# 卡通/二次元/彩底（快、默认）
python3 ~/.cursor/skills/remove-background/scripts/rembg_batch.py \
  {ASSETS}/split/ -o {ASSETS}/nobg/ -m isnet-anime

# 白底、写实或 isnet-anime 边缘残缺时
python3 ~/.cursor/skills/remove-background/scripts/rembg_batch.py \
  {ASSETS}/split/ -o {ASSETS}/nobg/ -m birefnet-general-lite
```

### Step 5: 裁边与留白

```bash
python3 ~/.cursor/skills/game-art-pipeline/scripts/crop_trim.py \
  {ASSETS}/nobg/ -o {ASSETS}/final/ --padding 4
```

### Step 6: 验收与交付

1. 用读图工具抽检成品图边缘、透明通道、风格一致性与无残留文字。
2. 拷贝到目标工程目录，并按工程规范更新导入配置或 CDN 清单：

```bash
cp {ASSETS}/final/*.png {PROJECT_DIR}/{target_path}/
```

## 常见避坑

- 同类图标/道具尽量放同一张宫格一次出图，比逐张生成风格一致得多。
- 抠图边缘有白边或误抠主体时，切换 `birefnet-general-lite` 或 `birefnet-general`。
- 交付后务必按工程规则执行构建/导入检查，确认游戏里实际可加载。
