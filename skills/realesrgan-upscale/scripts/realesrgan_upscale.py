#!/usr/bin/env python3

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path


SKILL_DIR = Path(__file__).resolve().parents[1]
RUNTIME_DIR = SKILL_DIR / ".runtime"
VENV_DIR = RUNTIME_DIR / ".venv"
VENV_PYTHON = VENV_DIR / "bin" / "python"
VENDOR_DIR = RUNTIME_DIR / "vendor"
BOOTSTRAP_ENV = "REALESRGAN_SKILL_BOOTSTRAPPED"

REPOS = {
    "BasicSR": {
        "url": "https://github.com/XPixelGroup/BasicSR.git",
        "commit": "8d56e3a045f9fb3e1d8872f92ee4a4f07f886b0a",
        "version_file": ("basicsr", "version.py"),
        "version": "1.4.2",
    },
    "Real-ESRGAN": {
        "url": "https://github.com/xinntao/Real-ESRGAN.git",
        "commit": "a4abfb2979a7bbff3f69f58f58ae324608821e27",
        "version_file": ("realesrgan", "version.py"),
        "version": "0.3.0",
    },
}

MODEL_SPECS = {
    "RealESRGAN_x4plus": {
        "netscale": 4,
        "urls": [
            "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth",
        ],
        "kind": "rrdb",
        "builder": {
            "num_in_ch": 3,
            "num_out_ch": 3,
            "num_feat": 64,
            "num_block": 23,
            "num_grow_ch": 32,
            "scale": 4,
        },
    },
    "RealESRNet_x4plus": {
        "netscale": 4,
        "urls": [
            "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.1/RealESRNet_x4plus.pth",
        ],
        "kind": "rrdb",
        "builder": {
            "num_in_ch": 3,
            "num_out_ch": 3,
            "num_feat": 64,
            "num_block": 23,
            "num_grow_ch": 32,
            "scale": 4,
        },
    },
    "RealESRGAN_x4plus_anime_6B": {
        "netscale": 4,
        "urls": [
            "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth",
        ],
        "kind": "rrdb",
        "builder": {
            "num_in_ch": 3,
            "num_out_ch": 3,
            "num_feat": 64,
            "num_block": 6,
            "num_grow_ch": 32,
            "scale": 4,
        },
    },
    "RealESRGAN_x2plus": {
        "netscale": 2,
        "urls": [
            "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.1/RealESRGAN_x2plus.pth",
        ],
        "kind": "rrdb",
        "builder": {
            "num_in_ch": 3,
            "num_out_ch": 3,
            "num_feat": 64,
            "num_block": 23,
            "num_grow_ch": 32,
            "scale": 2,
        },
    },
    "realesr-animevideov3": {
        "netscale": 4,
        "urls": [
            "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-animevideov3.pth",
        ],
        "kind": "srvgg",
        "builder": {
            "num_in_ch": 3,
            "num_out_ch": 3,
            "num_feat": 64,
            "num_conv": 16,
            "upscale": 4,
            "act_type": "prelu",
        },
    },
}


def run(cmd, *, env=None, cwd=None):
    subprocess.run(cmd, check=True, env=env, cwd=cwd)


def ensure_venv():
    if VENV_PYTHON.exists():
        return
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    run([sys.executable, "-m", "venv", "--system-site-packages", str(VENV_DIR)])


def ensure_extra_packages():
    check_code = """
import importlib.util
modules = {
    'addict': 'addict',
    'future': 'future',
    'lmdb': 'lmdb',
    'skimage': 'scikit-image',
    'yapf': 'yapf',
    'tqdm': 'tqdm',
}
missing = [pkg for mod, pkg in modules.items() if importlib.util.find_spec(mod) is None]
print("\\n".join(missing))
"""
    result = subprocess.run(
        [str(VENV_PYTHON), "-c", check_code],
        check=True,
        capture_output=True,
        text=True,
    )
    missing = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    if missing:
        run([str(VENV_PYTHON), "-m", "pip", "install", *missing])


def ensure_repo(name, spec):
    repo_dir = VENDOR_DIR / name
    if not repo_dir.exists():
        VENDOR_DIR.mkdir(parents=True, exist_ok=True)
        run(["git", "clone", "--filter=blob:none", spec["url"], str(repo_dir)])
        run(["git", "-C", str(repo_dir), "checkout", spec["commit"]])
    return repo_dir


def ensure_version_file(repo_dir: Path, version_path_parts, version: str):
    version_file = repo_dir.joinpath(*version_path_parts)
    if version_file.exists():
        return
    major_minor_patch = ", ".join(part for part in version.split("."))
    version_file.write_text(
        "__version__ = '{}'\n__gitsha__ = 'vendored'\nversion_info = ({})\n".format(
            version, major_minor_patch
        ),
        encoding="utf-8",
    )


def ensure_runtime():
    ensure_venv()
    ensure_extra_packages()
    for name, spec in REPOS.items():
        repo_dir = ensure_repo(name, spec)
        ensure_version_file(repo_dir, spec["version_file"], spec["version"])


def reexec_into_venv():
    env = os.environ.copy()
    env[BOOTSTRAP_ENV] = "1"
    os.execve(str(VENV_PYTHON), [str(VENV_PYTHON), __file__, *sys.argv[1:]], env)


def bootstrap_if_needed():
    already_bootstrapped = os.environ.get(BOOTSTRAP_ENV) == "1" and Path(sys.executable).resolve() == VENV_PYTHON.resolve()
    if already_bootstrapped:
        return
    ensure_runtime()
    reexec_into_venv()


def add_vendor_to_path():
    sys.path.insert(0, str(VENDOR_DIR / "BasicSR"))
    sys.path.insert(0, str(VENDOR_DIR / "Real-ESRGAN"))


def parse_args():
    parser = argparse.ArgumentParser(description="Upscale images with Real-ESRGAN.")
    parser.add_argument("inputs", nargs="+", help="Absolute input image paths")
    parser.add_argument("--output-dir", help="Optional shared output directory. Default: each input's directory")
    parser.add_argument(
        "--model-name",
        default="auto",
        choices=("auto", *sorted(MODEL_SPECS.keys())),
        help="Real-ESRGAN model. Default: auto",
    )
    parser.add_argument("--anime", action="store_true", help="Use the anime model")
    parser.add_argument("--outscale", type=float, default=4.0, help="Scale before optional fitting")
    parser.add_argument("--target-width", type=int, default=0, help="Optional final width")
    parser.add_argument("--target-height", type=int, default=0, help="Optional final height")
    parser.add_argument(
        "--fit",
        choices=("cover", "contain", "stretch"),
        default="cover",
        help="Fit mode when target width and height are set",
    )
    parser.add_argument("--wallpaper-8k", action="store_true", help="Shortcut for 7680x4320 output")
    parser.add_argument("--tile", type=int, default=512, help="Tile size")
    parser.add_argument("--tile-pad", type=int, default=10, help="Tile padding")
    parser.add_argument("--pre-pad", type=int, default=0, help="Pre padding")
    parser.add_argument("--suffix", default="_realesrgan", help="Output suffix")
    parser.add_argument("--ext", choices=("png", "jpg", "auto"), default="png", help="Output extension")
    parser.add_argument("--device", choices=("auto", "mps", "cuda", "cpu"), default="auto", help="Device override")
    parser.add_argument("--fp16", action="store_true", help="Use fp16 on CUDA")
    return parser.parse_args()


def normalize_args(args):
    if args.wallpaper_8k:
        args.target_width = 7680
        args.target_height = 4320
        if args.suffix == "_realesrgan":
            args.suffix = "_8k"
    if bool(args.target_width) != bool(args.target_height):
        raise SystemExit("target-width and target-height must be set together")
    if args.model_name == "auto":
        args.model_name = "RealESRGAN_x4plus_anime_6B" if args.anime else "RealESRGAN_x4plus"
    return args


def pick_device(torch, requested):
    if requested != "auto":
        return torch.device(requested)
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        return torch.device("mps")
    if torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")


def build_model(model_name):
    from basicsr.archs.rrdbnet_arch import RRDBNet
    from realesrgan.archs.srvgg_arch import SRVGGNetCompact

    spec = MODEL_SPECS[model_name]
    if spec["kind"] == "rrdb":
        return RRDBNet(**spec["builder"])
    return SRVGGNetCompact(**spec["builder"])


def ensure_model_path(model_name):
    from basicsr.utils.download_util import load_file_from_url

    weights_dir = VENDOR_DIR / "Real-ESRGAN" / "weights"
    weights_dir.mkdir(parents=True, exist_ok=True)
    model_path = weights_dir / f"{model_name}.pth"
    if model_path.is_file():
        return str(model_path)
    for url in MODEL_SPECS[model_name]["urls"]:
        try:
            return load_file_from_url(
                url=url,
                model_dir=str(weights_dir),
                progress=True,
                file_name=None,
            )
        except Exception as exc:
            print(f"Python download failed: {exc}")
            print(f"Retrying with curl for {url}")
            run(["curl", "-L", "-o", str(model_path), url])
            if model_path.is_file():
                return str(model_path)
    raise RuntimeError(f"Could not download weights for {model_name}")


def build_upsampler(args, device):
    from realesrgan import RealESRGANer

    spec = MODEL_SPECS[args.model_name]
    return RealESRGANer(
        scale=spec["netscale"],
        model_path=ensure_model_path(args.model_name),
        model=build_model(args.model_name),
        tile=args.tile,
        tile_pad=args.tile_pad,
        pre_pad=args.pre_pad,
        half=args.fp16 and device.type == "cuda",
        device=device,
    )


def fit_image(cv2, img, width, height, mode):
    src_h, src_w = img.shape[:2]
    if mode == "stretch":
        return cv2.resize(img, (width, height), interpolation=cv2.INTER_LANCZOS4)
    if mode == "contain":
        scale = min(width / src_w, height / src_h)
        resized = cv2.resize(
            img,
            (max(1, round(src_w * scale)), max(1, round(src_h * scale))),
            interpolation=cv2.INTER_LANCZOS4,
        )
        top = (height - resized.shape[0]) // 2
        bottom = height - resized.shape[0] - top
        left = (width - resized.shape[1]) // 2
        right = width - resized.shape[1] - left
        return cv2.copyMakeBorder(resized, top, bottom, left, right, cv2.BORDER_REPLICATE)
    scale = max(width / src_w, height / src_h)
    resized = cv2.resize(
        img,
        (max(1, round(src_w * scale)), max(1, round(src_h * scale))),
        interpolation=cv2.INTER_LANCZOS4,
    )
    crop_x = max(0, (resized.shape[1] - width) // 2)
    crop_y = max(0, (resized.shape[0] - height) // 2)
    return resized[crop_y:crop_y + height, crop_x:crop_x + width]


def resolve_output_path(input_path: Path, args):
    output_dir = Path(args.output_dir).expanduser().resolve() if args.output_dir else input_path.parent
    extension = input_path.suffix.lstrip(".") if args.ext == "auto" else args.ext
    return output_dir / f"{input_path.stem}{args.suffix}.{extension}"


def read_image(cv2, np, path: Path):
    data = np.fromfile(str(path), dtype=np.uint8)
    if data.size == 0:
        return None
    image = cv2.imdecode(data, cv2.IMREAD_UNCHANGED)
    if image is not None:
        return image

    tmp_dir = RUNTIME_DIR / "tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".png", dir=tmp_dir, delete=False) as tmp_file:
        tmp_path = Path(tmp_file.name)
    try:
        run(["sips", "-s", "format", "png", str(path), "--out", str(tmp_path)])
        converted = np.fromfile(str(tmp_path), dtype=np.uint8)
        if converted.size == 0:
            return None
        return cv2.imdecode(converted, cv2.IMREAD_UNCHANGED)
    except Exception:
        return None
    finally:
        tmp_path.unlink(missing_ok=True)


def write_image(cv2, output_path: Path, image):
    ext = output_path.suffix.lower() or ".png"
    ok, encoded = cv2.imencode(ext, image)
    if not ok:
        return False
    encoded.tofile(str(output_path))
    return True


def process_one(cv2, np, torch, input_path: Path, args, device):
    img = read_image(cv2, np, input_path)
    if img is None:
        raise RuntimeError(f"Could not read image: {input_path}")

    print(f"Upscaling {input_path.name} on {device.type} with {args.model_name}")
    upsampler = build_upsampler(args, device)
    try:
        output, _ = upsampler.enhance(img, outscale=args.outscale)
    except RuntimeError:
        if device.type != "mps":
            raise
        print("MPS failed, retrying on CPU")
        cpu_device = torch.device("cpu")
        output, _ = build_upsampler(args, cpu_device).enhance(img, outscale=args.outscale)

    if args.target_width and args.target_height:
        output = fit_image(cv2, output, args.target_width, args.target_height, args.fit)

    output_path = resolve_output_path(input_path, args)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not write_image(cv2, output_path, output):
        raise RuntimeError(f"Could not write output: {output_path}")
    print(f"Saved {output_path}")


def main():
    bootstrap_if_needed()
    add_vendor_to_path()

    import cv2
    import numpy as np
    import torch

    args = normalize_args(parse_args())
    device = pick_device(torch, args.device)

    for raw_input in args.inputs:
        input_path = Path(raw_input).expanduser().resolve()
        if not input_path.is_file():
            raise SystemExit(f"Missing input file: {input_path}")
        process_one(cv2, np, torch, input_path, args, device)


if __name__ == "__main__":
    main()
