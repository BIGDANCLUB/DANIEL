"""Colab runtime bootstrap and batch processing. Only for use with the user's own bundle."""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT.parent
FRAMES = WORK / "frames"
PY = WORK / ".venv/bin/python"
TOOLS = ROOT / "colab"


def run(*cmd, **kw):
    return subprocess.run([str(w) for w in cmd], check=True, **kw)


def prepare():
    run("apt-get", "-qq", "update")
    run(
        "apt-get",
        "-qq",
        "install",
        "-y",
        "--no-install-recommends",
        "libvulkan1",
        "libegl1",
        "libgl1",
        "libglx0",
        "libx11-6",
        "libxfixes3",
        "libxi6",
        "libxrender1",
        "libxkbcommon0",
        "libsm6",
        "libxxf86vm1",
        "libxrandr2",
        "libxcursor1",
        "libxinerama1",
        "libwayland-client0",
        "libwayland-cursor0",
        "libxkbcommon-x11-0",
        "ffmpeg",
    )
    if not shutil.which("uv"):
        run(sys.executable, "-m", "pip", "install", "-q", "uv")
    if not PY.exists():
        run("uv", "venv", "--python", "3.13", PY.parents[1])
    run("uv", "pip", "install", "--python", PY, "bpy==5.3.1", "pillow>=10,<13")


def graphics_env(env, library):
    # Select the NVIDIA implementation for the child process only.
    icd = WORK / "nv_icd.json"
    egl = WORK / "nv_egl.json"
    icd.write_text(
        json.dumps(
            {
                "file_format_version": "1.0.0",
                "ICD": {"library_path": library, "api_version": "1.3.0"},
            }
        )
    )
    egl.write_text(
        json.dumps(
            {
                "file_format_version": "1.0.0",
                "ICD": {"library_path": "libEGL_nvidia.so.0"},
            }
        )
    )
    return dict(
        env,
        VK_ICD_FILENAMES=str(icd),
        VK_DRIVER_FILES=str(icd),
        __EGL_VENDOR_LIBRARY_FILENAMES=str(egl),
    )


def graphics_libs(version):
    """Extract just the matching user-space libraries if the VM only exposes CUDA."""
    dest = WORK / ("graphics-" + version)
    dest.mkdir(exist_ok=True)
    marker = dest / ".complete"
    if marker.exists():
        return dest
    name = "NVIDIA-Linux-x86_64-" + version + ".run"
    url = "https://download.nvidia.com/XFree86/Linux-x86_64/" + version + "/" + name
    print("NVIDIA の描画ライブラリを準備します。", version, flush=True)
    with urllib.request.urlopen(url + ".sha256sum", timeout=60) as response:
        expected = response.read().decode().split()[0].lower()
    archive = WORK / name
    urllib.request.urlretrieve(url, archive)
    with archive.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != expected:
            raise ValueError("NVIDIA SHA256")
    # Do not install a driver or replace any kernel or system components.
    import tempfile

    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        run("sh", archive, "--extract-only", cwd=temp)
        extracted = Path(temp) / archive.stem
        for file in extracted.glob("lib*.so*"):
            if not file.name.startswith(
                ("libnvidia-", "libEGL_nvidia.", "libGLX_nvidia.", "libGLESv")
            ):
                continue
            target = dest / file.name
            shutil.copy2(file, target)
            if file.name.endswith(".so." + version):
                soname = file.name[: -len(version)] + "0"
                if file.name.startswith("libGLESv1"):
                    soname = file.name[: -len(version)] + "1"
                if file.name.startswith("libGLESv2"):
                    soname = file.name[: -len(version)] + "2"
                if not (dest / soname).exists():
                    (dest / soname).symlink_to(target.name)
    if not (dest / "libEGL_nvidia.so.0").exists():
        raise RuntimeError("libEGL_nvidia がありません")
    marker.touch()
    archive.unlink()
    return dest


def gpu_environment():
    version = (
        subprocess.check_output(
            ["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
            text=True,
        )
        .splitlines()[0]
        .strip()
    )
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,3}", version):
        raise RuntimeError("GPU ドライバーを確認できません。")
    env = os.environ.copy()
    env.pop("LIBGL_ALWAYS_SOFTWARE", None)

    def test(conf):
        p = subprocess.run(
            [PY, TOOLS / "render_frames.py", "--probe", "--frames", FRAMES],
            env=conf,
            check=False,
            capture_output=True,
            text=True,
        )
        if p.returncode == 0:
            print(p.stdout.strip(), flush=True)
            return True
        print("GPU の別の描画方法を確認します。", flush=True)
        return False

    if test(env):
        return env
    for attempt in range(2):
        if attempt:
            d = graphics_libs(version)
            env["LD_LIBRARY_PATH"] = str(d) + ":" + env.get("LD_LIBRARY_PATH", "")
        for lib in ("libEGL_nvidia.so.0", "libGLX_nvidia.so.0"):
            candidate = graphics_env(env, lib)
            if test(candidate):
                return candidate
    raise RuntimeError(
        "この環境では EEVEE が GPU を使えません。Colab で別の GPU ランタイムを選んでください。"
    )


def verify(path):
    meta = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                path,
            ]
        )
    )
    v = next(s for s in meta["streams"] if s["codec_type"] == "video")
    a = next(s for s in meta["streams"] if s["codec_type"] == "audio")
    if (
        (v["width"], v["height"], v["r_frame_rate"], int(v["nb_frames"]))
        != (1080, 1920, "30/1", 1500)
        or a["codec_name"] != "aac"
        or abs(float(meta["format"]["duration"]) - 50) > 0.05
    ):
        raise RuntimeError("完成動画の長さ・解像度・音声を確認してください。")
    print("完成　1080×1920　30fps　50秒　音声あり", flush=True)


def main():
    prepare()
    env = gpu_environment()
    print("全1500コマを書き出します。", flush=True)
    # Keep the notebook cell output short, retain full diagnostics locally.
    with (
        (WORK / "render.log").open("w") as log,
        subprocess.Popen(
            [PY, "-u", TOOLS / "render_frames.py", "--frames", FRAMES],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        ) as p,
    ):
        for line in p.stdout:
            log.write(line)
            log.flush()
            match = re.search(r"(\d{4})\.png", line)
            if (
                (match and int(match[1]) % 50 == 0)
                or "残り" in line
                or "描画環境" in line
            ):
                print(line.strip(), flush=True)
        if p.wait():
            print((WORK / "render.log").read_text()[-1800:])
            raise RuntimeError(
                "EEVEE が中断されました。ランタイムが残っていれば同じセルで再開できます。"
            )
    path = WORK / "draft1.mp4"
    run(PY, TOOLS / "finish.py", "--frames", FRAMES, "--output", path)
    verify(path)


if __name__ == "__main__":
    main()
