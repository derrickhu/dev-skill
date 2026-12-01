---
name: remove-background
description: Remove image backgrounds to create transparent PNGs using rembg with BiRefNet deep learning models. Supports single and batch processing. Use when the user needs background removal, image cutout, transparent PNG generation, matting, or rembg usage.
---

# Remove Background

Remove image backgrounds using rembg + BiRefNet models → transparent-background PNGs. Optimized for macOS Apple Silicon with CPU multi-threading.

## Requirements

- Python 3, `rembg` >= 2.0, `onnxruntime` >= 1.19, `Pillow`
- Install: `pip3 install rembg onnxruntime Pillow`
- Models auto-download to `~/.u2net/` on first use

## Models

| Model | Size | Speed (M2) | Use Case |
|-------|------|-----------|----------|
| `birefnet-general` | 928MB | ~9.5s | **Default** — highest quality |
| `birefnet-general-lite` | 214MB | ~4.6s | Good quality, faster |
| `u2net` | 176MB | ~3s | Basic, fastest |
| `isnet-anime` | 168MB | ~3s | Anime/illustration |

## Single Image

```bash
python3 {SKILL_DIR}/scripts/rembg_single.py <input_image> [-o output.png] [-m model_name]
```

```bash
# Default model:
python3 {SKILL_DIR}/scripts/rembg_single.py photo.jpg

# Specify output and model:
python3 {SKILL_DIR}/scripts/rembg_single.py photo.jpg -o photo_transparent.png -m birefnet-general-lite
```

## Batch Processing

```bash
python3 {SKILL_DIR}/scripts/rembg_batch.py <input_dir> [-o output_dir] [-m model_name]
```

```bash
# Process all images, output to <input_dir>_nobg/:
python3 {SKILL_DIR}/scripts/rembg_batch.py ./assets/pets/

# Specify output directory:
python3 {SKILL_DIR}/scripts/rembg_batch.py ./assets/pets/ -o ./assets/pets_transparent/
```

Session loads once and reuses across all images for efficiency.

## Critical Notes

1. **NEVER use CoreMLExecutionProvider** — hangs indefinitely on macOS. Always use `CPUExecutionProvider` only.
2. **`OMP_NUM_THREADS=8`** — already configured in scripts for multi-core acceleration.
3. **All print with `flush=True`** — prevents output buffering.
4. **Load session once** for batch processing — model loading takes seconds.
5. **Output must be PNG** — RGBA transparency requires PNG.
6. **Stuck process?** — likely triggered CoreML compilation. Kill with `kill -9` and re-run.
