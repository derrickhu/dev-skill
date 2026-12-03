# 2D 美术拆层 / 抠图 / 微动效四合一工作站实战与复盘手册

本手册沉淀 `colab_2d_studio.ipynb`（`See-Through` · `BiRefNet` · `LivePortrait` · `Qwen-Image-Layered`）在 Colab L4 / T4 上的全部真实部署踩坑修复，以及**最重要的实机美术验收复盘**，确保后续项目不走回头路。

---

## 1. 四大引擎部署踩坑与已固化修复（均已合入 `colab_2d_studio.ipynb`）

| 序号 | 真实报错现象 | 根因定位 | 固化解决方案 |
|---|---|---|---|
| **1** | See-Through / LivePortrait `uv pip install` 缺少 wheel 或 C++ 编译失败 | Colab 宿主已升级 **Python 3.13**，两仓库依赖尚未适配 3.13 | 用 `uv venv --python 3.12`（See-Through / Qwen）与 `--python 3.10`（LivePortrait）完全隔离 |
| **2** | See-Through 安装依赖报 `Distribution not found at: file:///content/common` | `requirements.txt` 含相对路径 `-e ./common`，把清理后的 req 放进 `/tmp` 执行会丢失相对基准目录 | 将 `.req_clean.txt` 写在 `SEETHROUGH_DIR` 内并传 `cwd=str(SEETHROUGH_DIR)` |
| **3** | See-Through 自检 `ValueError: Key backend: 'module://matplotlib_inline.backend_inline' is not a valid value` | Colab 宿主注入 `MPLBACKEND`，隔离 venv 内未装 `matplotlib-inline` | Cell 2 与所有子进程 `env` 强制设置 `MPLBACKEND=Agg` |
| **4** | BiRefNet 推理报 `Input type (float) and bias type (c10::Half) should be the same` | BiRefNet 权重在部分版本下为 fp16/bf16，而 `ToTensor()` 默认输出 fp32 | 输入张量显式对齐模型 dtype：`.to("cuda", dtype=next(BIREFNET_MODEL.parameters()).dtype)` |
| **5** | BiRefNet 加载报 `SafetensorError: Error while deserializing header: header too large` | 上次 Colab 断连时 Google Drive FUSE 缓存的 `model.safetensors` 写入不完整 | 捕获 `SafetensorError` 自动 `shutil.rmtree` Drive 对应缓存目录并 `force_download=True` 重拉 |
| **6** | **T4 (`sm_75`) 跑 See-Through 无论输入分辨率大小均报 `CUDA out of memory. Tried to allocate 19.84 GiB`** | See-Through 内部固定高分辨率 ~20 层 3D 注意力；T4 不支持 `bf16` FlashAttention-2 / MemEfficient SDPA，退化为 $O(N^2)$ Math 注意力 | 当 `cc_major < 8`（T4）时自动注入轻量 SDPA 包装器：长序列 `bf16/fp32` 临时转 `fp16` 走 Cutlass `mem_efficient_sdp`（显存从 19.84GB 降至 <0.5GB）再转回原 dtype，同时叠加 `--resolution 1024 --group_offload` |
| **7** | **L4 (`22GB VRAM`, `53GB RAM`) 跑标准 `inference_psd.py` 默认 1280 分辨率在 `marigold 4/4` 结束后 `HTTP 530`；切换 `inference_psd_quantized.py` 又在 Colab CUDA 13.0 下报 `bitsandbytes: CUBLAS_STATUS_NOT_INITIALIZED`** | 1280 默认分辨率下 23 层 PSD 合成撑爆 53GB RAM；而 `bitsandbytes 4-bit` 在 Colab CUDA 13.0 + PyTorch 2.8 cu128 存在 `cublasCreate` 兼容性 Bug | **避开 `bitsandbytes` 改用纯 PyTorch `bf16`**：L4（22GB VRAM）跑标准 `inference_psd.py --resolution 1024`（省 36% 内存且全留 GPU 不挤占 CPU RAM）+ 运行前释放 `BIREFNET_MODEL`（再省 3GB RAM）；T4（`<18GB`）优先用纯 bf16 的 `inference_psd_blockswap.py --resolution 1024` + `fp16` SDPA 包装器 |

---

## 2. 实机美术验收血泪复盘（极其重要！）

在 `game2D_duanju` 中，我们曾用 L4 跑通全 9 位男主与全 9 套女主的 LivePortrait 动态图集，并结合 PixiJS `SimplePlane` 柔体网格做了首页互动动作，**最终用户真机验收反馈「效果非常不好」并全部回退至原版高清立绘**。核心教训永久固化如下：

### 教训 A：LivePortrait + 局部贴头图集在风格化 2D 立绘上的硬伤
1. **单帧截图好看 ≠ 实机动态高级**：
   - 在 `1:1` 静态抽帧拼图里，LivePortrait 的眨眼和微笑看似清晰无接缝；但在游戏 60fps 连续播放时，**写实人脸微表情算法驱动二次元/2.5D 精绘立绘**容易产生「恐怖谷/塑料感/五官轻微扭曲」，反而破坏原画本身的冷艳高级质感。
2. **二次驱动会严重衰减眨眼幅度**：
   - 若用「已驱动过的卡通视频」再去驱动其他角色，眨眼幅度会折损约 50%（只剩半睁眼）；必须始终由真人预设（如 `d1.pkl`、`d14.mp4`、`d0.mp4`）直驱。
3. **长发/局部贴片与全局网格的违和感**：
   - 在没有真实分层骨骼的整张立绘上，用 `SimplePlane` 做整体摇曳和裙摆波浪，在强线条/高对比度立绘上容易呈现「果冻变形感」，不如静止高清原画 + 极克制像素级原位眨眼（`v17` 方案）耐看。

### 教训 B：现有多姿态整图立绘无法直接做「纸娃娃换装」
- 对苏晚 9 套服装做真实交叉拼接测试后证实：
  - 前 3 套为垂手站立，其余包含插兜、举折扇遮肩、披肩大衣、叉腰大拖尾（画布宽 `348px` ~ `756px` 差异巨大）；
  - 长发垂覆肩胸与盘发混杂，且跨批次立绘（`v10` 冷白光 vs `v13` 暖象牙光）肤色不统一。
- **工程结论**：要做真正高质量的纸娃娃换装，**必须**从源头建立「统一锁定姿势的素体 + 像素级对齐的分层衣物」；在现有整图立绘上，最多只适合叠加不切躯干的**独立配饰层**（皇冠、发饰、耳饰、光环）。

### 教训 C：铁律——「1 角色真机验收过关 → 再批量铺开」
- 未来任何角色动态升级（包括下一步的 **See-Through 拆件绑骨骼**），**绝对禁止**在未让用户于真实游戏运行画面（微信开发者工具 / Unity 编辑器）肉眼确认 1 个标杆角色前，就批量跑全角色并改动全仓代码！

---

## 3. 下一步演进路线：See-Through 自动拆件 → 真·骨骼绑定

相比「整图网格形变」和「LivePortrait 贴脸」，2D 游戏立绘真正能做到高质感动作（抬手、转头、头发分层次飘动、服装部件自然随动）的正道是**多图层拆件 + 层级骨骼**：

1. **Step 1（待验证）**：用 `See-Through`（优先 L4 24GB，或 T4 + `fp16` SDPA 补丁）对 1 张代表立绘跑出带遮挡补全的 `.psd` + `layers/*.png` + `layers.json`。
   - **关键预检指标**：看 `preview_grid.jpg` 确认以下部件是否干净分离且遮挡区补全无重影：
     - `后发` / `躯干` / `左臂` / `右臂` / `头与脸` / `前发` / `裙摆或外套` / `配饰`。
2. **Step 2（按拆层质量分流）**：
   - 若拆层干净度 ≥ 85%：直接导入 **Spine / Live2D**（或 PixiJS 层级容器枢轴骨架 `LayeredLiveActor`）做单角色真机 Demo 验证；
   - 若仅头/发/衣分离良好、手臂与衣袖黏连：仅绑定**头部+前后发丝+披风/配饰**的优雅微动，保持躯干手臂原画零变形。
3. **3D 游戏并行路线（待演进）**：对于 Unity 3D 角色模型，后续可在同体系下扩展 **`UniRig`**（Colab L4/A100 自动生成骨骼与蒙皮权重导出 FBX/GLB），统一沉淀到本技能 `notebooks/` 与 `references/`。
