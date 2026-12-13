"""EEVEE render entry point for the packaged master, running under CPython 3.13."""

import argparse
from pathlib import Path

import bpy
import gpu
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def valid(path, size):
    if not path.is_file():
        return False
    try:
        with Image.open(path) as im:
            im.verify()
            return im.size == size
    except (OSError, ValueError, SyntaxError):
        return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", type=Path, required=True)
    parser.add_argument(
        "--allow-software", action="store_true", help="For local tests only"
    )
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int, default=1500)
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--percent", type=int, default=100)
    a = parser.parse_args()
    if not 1 <= a.start <= a.end <= 1500:
        raise ValueError("Invalid range")
    gpu.init()
    gpuinfo = f"{gpu.platform.backend_type_get()} / {gpu.platform.vendor_get()} / {gpu.platform.renderer_get()}"
    print("描画環境", gpuinfo, flush=True)
    if not a.allow_software and "NVIDIA" not in gpuinfo.upper():
        raise RuntimeError(
            "EEVEE が NVIDIA GPU を使えません。ソフトウェア描画を停止しました。"
        )
    if a.probe:
        return
    bpy.ops.wm.open_mainfile(
        filepath=str(ROOT / "scenes/scene_01.blend"), load_ui=False, use_scripts=False
    )
    s = bpy.context.scene
    if s.frame_end != 1500 or len(s.timeline_markers) != 31:
        raise ValueError("Wrong scene")
    r = s.render
    r.engine = "BLENDER_EEVEE"
    r.fps, r.fps_base = 30, 1.0
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, a.percent
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    r.image_settings.compression = 14
    r.use_file_extension = True
    r.use_overwrite = False
    r.use_placeholder = False
    r.use_sequencer = False
    s.eevee.taa_render_samples = a.samples
    s.frame_start, s.frame_end, s.frame_step = a.start, a.end, 1
    folder = a.frames.resolve()
    folder.mkdir(exist_ok=True, parents=True)
    r.filepath = str(folder / "####")
    frames = [folder / f"{f:04d}.png" for f in range(a.start, a.end + 1)]
    size = (1080 * a.percent // 100, 1920 * a.percent // 100)
    for file in frames:
        if file.is_file() and not valid(file, size):
            file.unlink()
    pending = sum(not p.is_file() for p in frames)
    print("残り", pending, "コマ", flush=True)
    if pending:
        result = bpy.ops.render.render(animation=True)
        if "FINISHED" not in result:
            raise RuntimeError("EEVEE が中断されました")
    if any(not valid(p, size) for p in frames):
        raise RuntimeError(
            "不足または破損したPNGがあります。もう一度実行してください。"
        )


if __name__ == "__main__":
    main()
