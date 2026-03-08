---
name: video-wallpaper-frame
description: Use when the user wants to turn a short video or animated wallpaper into one static image by automatically choosing a good frame. Works well for short anime loops, MP4/MOV/WebM clips, and video wallpaper sources. Saves one final PNG beside the source video by default and removes temporary candidate frames automatically.
---

# Video Wallpaper Frame

Use this skill to extract one static wallpaper frame from a short video without leaving behind folders full of screenshots.

## Quick Start

Run `scripts/video_wallpaper_frame.py` with one or more absolute video paths.

```bash
python3 scripts/video_wallpaper_frame.py "/abs/path/video.mp4"
python3 scripts/video_wallpaper_frame.py "/abs/path/a.mp4" "/abs/path/b.mov"
python3 scripts/video_wallpaper_frame.py "/abs/path/video.mp4" --output-dir "/abs/output"
```

## Defaults

- Output path: the same directory as each source video.
- Output filename: `<video-stem>_wallpaper.png`
- Output format: `png`
- Resolution: original frame resolution from the video
- Temporary candidate frames: created in a temporary directory and deleted automatically

## Selection Rule

The script samples a small set of evenly spaced frames across the clip, scores them by edge clarity and stability, and keeps the strongest candidate as the final wallpaper frame.

This is meant for short animated loops where adjacent frames are similar and the best frame is usually the sharpest one.

## Notes

- Pass absolute paths.
- The script overwrites the final output if it already exists.
- It does not leave contact sheets, candidate-frame folders, or other artifacts in the source video directory.
- Requires `ffmpeg` and `ffprobe`.
- If Pillow is missing, the script bootstraps a tiny runtime venv under the skill directory and installs only what it needs.

## Verification

After export, verify the result with:

```bash
sips -g pixelWidth -g pixelHeight "/abs/path/video_wallpaper.png"
```
