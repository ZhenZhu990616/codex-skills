#!/usr/bin/env python3

import argparse
import importlib.util
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


SKILL_DIR = Path(__file__).resolve().parents[1]
RUNTIME_DIR = SKILL_DIR / ".runtime"
VENV_DIR = RUNTIME_DIR / ".venv"
VENV_PYTHON = VENV_DIR / "bin" / "python"
BOOTSTRAP_ENV = "VIDEO_WALLPAPER_FRAME_BOOTSTRAPPED"


def run(cmd, *, capture_output=False, text=True):
    return subprocess.run(cmd, check=True, capture_output=capture_output, text=text)


def ensure_runtime():
    if VENV_PYTHON.exists():
        return
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    run([sys.executable, "-m", "venv", "--system-site-packages", str(VENV_DIR)])


def ensure_pillow():
    if importlib.util.find_spec("PIL") is not None:
        return
    ensure_runtime()
    run([str(VENV_PYTHON), "-m", "pip", "install", "pillow"])


def bootstrap_if_needed():
    if importlib.util.find_spec("PIL") is not None:
        return
    already_bootstrapped = (
        os.environ.get(BOOTSTRAP_ENV) == "1"
        and Path(sys.executable).resolve() == VENV_PYTHON.resolve()
    )
    if already_bootstrapped:
        return
    ensure_pillow()
    env = os.environ.copy()
    env[BOOTSTRAP_ENV] = "1"
    os.execve(str(VENV_PYTHON), [str(VENV_PYTHON), __file__, *sys.argv[1:]], env)


def require_binary(name):
    path = shutil.which(name)
    if not path:
        raise SystemExit(f"Missing required executable: {name}")
    return path


def parse_args():
    parser = argparse.ArgumentParser(description="Pick one good wallpaper frame from a short video.")
    parser.add_argument("inputs", nargs="+", help="Absolute video paths")
    parser.add_argument("--output-dir", help="Optional shared output directory. Default: beside each video")
    parser.add_argument("--suffix", default="_wallpaper", help="Output suffix before .png")
    parser.add_argument(
        "--candidate-count",
        type=int,
        default=0,
        help="Number of candidate frames to score. Default: auto based on duration",
    )
    return parser.parse_args()


def ffprobe_video(ffprobe_bin, input_path):
    result = run(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=index,codec_type,width,height",
            "-of",
            "json",
            str(input_path),
        ],
        capture_output=True,
    )
    payload = json.loads(result.stdout)
    video_stream = next((s for s in payload.get("streams", []) if s.get("codec_type") == "video"), None)
    if not video_stream:
        raise RuntimeError(f"No video stream found: {input_path}")
    duration = float(payload.get("format", {}).get("duration", 0) or 0)
    if duration <= 0:
        raise RuntimeError(f"Could not determine duration: {input_path}")
    return {
        "duration": duration,
        "width": int(video_stream["width"]),
        "height": int(video_stream["height"]),
    }


def pick_candidate_count(duration, explicit_count):
    if explicit_count > 0:
        return explicit_count
    return max(6, min(24, round(duration * 2)))


def build_timestamps(duration, count):
    return [duration * (i + 1) / (count + 1) for i in range(count)]


def extract_candidate(ffmpeg_bin, input_path, output_path, timestamp):
    run(
        [
            ffmpeg_bin,
            "-hide_banner",
            "-loglevel",
            "error",
            "-ss",
            f"{timestamp:.6f}",
            "-i",
            str(input_path),
            "-frames:v",
            "1",
            "-y",
            str(output_path),
        ]
    )


def image_stats(image):
    histogram = image.histogram()
    total = sum(histogram)
    mean = sum(i * c for i, c in enumerate(histogram)) / total
    variance = sum(((i - mean) ** 2) * c for i, c in enumerate(histogram)) / total
    return mean, math.sqrt(variance)


def score_frame(image_path):
    from PIL import Image, ImageFilter

    with Image.open(image_path) as img:
        gray = img.convert("L")
        brightness_mean, _ = image_stats(gray)
        edges = gray.filter(ImageFilter.FIND_EDGES)
        edge_mean, edge_std = image_stats(edges)

    brightness_penalty = abs(brightness_mean - 180.0)
    return (
        edge_std,
        edge_mean,
        -brightness_penalty,
    )


def choose_best_candidate(candidate_paths):
    scored = [(score_frame(path), path) for path in candidate_paths]
    scored.sort(key=lambda item: item[0], reverse=True)
    return scored[0][1]


def resolve_output_path(input_path, output_dir, suffix):
    final_dir = Path(output_dir).expanduser().resolve() if output_dir else input_path.parent
    return final_dir / f"{input_path.stem}{suffix}.png"


def process_video(ffmpeg_bin, ffprobe_bin, input_path, args):
    meta = ffprobe_video(ffprobe_bin, input_path)
    candidate_count = pick_candidate_count(meta["duration"], args.candidate_count)
    timestamps = build_timestamps(meta["duration"], candidate_count)
    output_path = resolve_output_path(input_path, args.output_dir, args.suffix)

    print(
        f"Selecting wallpaper frame for {input_path.name} "
        f"({meta['width']}x{meta['height']}, {meta['duration']:.2f}s, {candidate_count} candidates)"
    )

    with tempfile.TemporaryDirectory(prefix="video-wallpaper-frame-") as tmp_dir_name:
        tmp_dir = Path(tmp_dir_name)
        candidate_paths = []
        for idx, timestamp in enumerate(timestamps, start=1):
            candidate_path = tmp_dir / f"candidate_{idx:03d}.png"
            extract_candidate(ffmpeg_bin, input_path, candidate_path, timestamp)
            candidate_paths.append(candidate_path)

        best_path = choose_best_candidate(candidate_paths)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(best_path, output_path)

        selected_index = candidate_paths.index(best_path)
        selected_time = timestamps[selected_index]
        print(f"Saved {output_path}")
        print(f"Selected timestamp: {selected_time:.3f}s")


def main():
    bootstrap_if_needed()
    ffmpeg_bin = require_binary("ffmpeg")
    ffprobe_bin = require_binary("ffprobe")
    args = parse_args()

    for raw_input in args.inputs:
        input_path = Path(raw_input).expanduser().resolve()
        if not input_path.is_file():
            raise SystemExit(f"Missing input file: {input_path}")
        process_video(ffmpeg_bin, ffprobe_bin, input_path, args)


if __name__ == "__main__":
    main()
