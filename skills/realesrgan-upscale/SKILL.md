---
name: realesrgan-upscale
description: Use when the user wants to upscale one or more images with Real-ESRGAN, especially wallpapers, anime illustrations, screenshots, or video frames. The bundled script bootstraps Real-ESRGAN on first run and saves results beside the originals by default.
---

# Real-ESRGAN Upscale

Use this skill for AI image upscaling with Real-ESRGAN.

## Quick Start

Run `scripts/realesrgan_upscale.py`. Do not manually set up a venv, clone repos, or download weights unless the script fails; it does that itself on first run.

Common commands:

```bash
python3 scripts/realesrgan_upscale.py "/abs/path/image.png"
python3 scripts/realesrgan_upscale.py "/abs/path/image.png" --anime --wallpaper-8k
python3 scripts/realesrgan_upscale.py "/abs/path/a.png" "/abs/path/b.png" --output-dir "/abs/output"
```

## Defaults

- Output path: the same directory as each input image.
- Output format: `png`.
- Output suffix: `_realesrgan`.
- Device: prefer `mps` on Apple Silicon, then `cuda`, then `cpu`.
- Model: `RealESRGAN_x4plus` by default.

## Model Choice

- Add `--anime` for anime, illustrations, VTuber frames, game art, or stylized wallpapers. This switches to `RealESRGAN_x4plus_anime_6B`.
- Leave `--anime` off for photos or general images.

## Wallpaper Flow

- For standard 8K wallpaper output, use `--wallpaper-8k`.
- `--wallpaper-8k` sets `7680x4320`, uses `cover` fitting, and changes the default suffix to `_8k`.
- For other exact sizes, use `--target-width <w> --target-height <h>`.

## What The Script Does

On first run, `scripts/realesrgan_upscale.py` will:

1. Create a runtime venv under `.runtime/.venv`.
2. Clone pinned `BasicSR` and `Real-ESRGAN` sources under `.runtime/vendor/`.
3. Install the minimal extra Python packages needed by the official code.
4. Download model weights, with `curl` fallback if Python TLS verification fails.
5. Run the upscale and save the output.

## Verification

After writing output, verify dimensions with:

```bash
sips -g pixelWidth -g pixelHeight "/abs/path/output.png"
```

## Notes

- Always pass absolute input paths.
- Originals are preserved; outputs are written as new files.
- Keep the default `png` when the user wants the least extra compression.
- On macOS, the script falls back to `sips` when OpenCV cannot decode HEIF/HEIC or Unicode paths directly.
