"""Small repeating swatches, in sRGB, with tangent-space fibre normals."""

import io
import numpy as np
from PIL import Image, ImageDraw


def swatch(key):
    n = 512 if key in ("Melton", "Check") else 256
    y, x = np.mgrid[:n, :n] / n
    rng = np.random.default_rng(25)
    noise = rng.normal(size=x.shape)

    def wave(f):
        return np.sin(2 * np.pi * f)

    fine = wave(64 * (x + y) + 0.12 * wave(32 * x))
    h = noise * 0.14 + fine * 0.12
    if key in ("Melton", "Check"):
        nap = Image.new("L", (n, n), 128)
        draw = ImageDraw.Draw(nap)
        for a, b, length, t, c in rng.random((32000, 5)):
            X, Y = a * n, b * n
            dx, dy = np.cos(6.28 * t) * length * 12, np.sin(6.28 * t) * length * 9 + 3
            for j in ([0, n] if X < 14 else [0, -n] if X > n - 14 else [0]):
                for k in ([0, n] if Y < 14 else [0, -n] if Y > n - 14 else [0]):
                    draw.line((X + j, Y + k, X + j + dx, Y + k + dy), int(c * 230 + 12))
        fuzz = (np.array(nap).astype(float) - 128) / 100
        h += fuzz * 0.53
    if key == "Melton":
        rgb = [237, 222, 196]
        h += 0.08 * wave(128 * y) * wave(98 * x)
    elif key == "Check":

        def warp(u):
            r = np.minimum(u, 1 - u)
            c = np.where((r < 0.135)[..., None], [23, 34, 62], [193, 31, 48])
            for a, w, col in [
                (0.171, 0.014, [27, 34, 61]),
                (0.207, 0.012, [27, 34, 61]),
                (0.34, 0.029, [102, 20, 47]),
                (0.34, 0.009, [252, 193, 119]),
                (0.492, 0.006, [253, 220, 180]),
                (0.042, 0.009, [112, 157, 173]),
            ]:
                c = np.where((abs(r - a) < w)[..., None], col, c)
            return c

        rgb = (
            warp(x) * 0.44
            + warp(y) * 0.44
            + 0.12 * np.where((fine > 0)[..., None], warp(x), warp(y))
        )
        h += 0.3 * fine
    elif key == "Selvedge":
        rgb = [42, 62, 96]
        h += 0.64 * fine + 0.24 * wave(80 * x)
    elif key == "Walnut":
        rgb = [160, 88, 41]
        h += 0.7 * wave(15 * y + 0.4 * wave(x) + 0.19 * wave(3 * x)) + 0.28 * wave(
            29 * y + 0.27 * wave(2 * x)
        )
    elif key == "Cord":
        rgb = [205, 165, 116]
        h += 0.78 * wave(9 * x + 3 * y)
    elif key == "Rib":
        rgb = [163, 24, 40]
        h += 0.84 * wave(14 * x) + 0.4 * wave(25 * y + 0.27 * wave(14 * x))
    else:
        rgb = [89, 49, 36]
    rgb = np.array(rgb) * (1 + h[..., None] * (0.159 if key == "Melton" else 0.19))
    z = np.ones_like(x)
    sy, sx = np.gradient(h)
    normal = np.stack((-sx, -sy, z * (2.2 if key == "Melton" else 1.65)), axis=-1)
    return rgb, 127.5 + 127.5 * normal / np.linalg.norm(normal, axis=-1, keepdims=True)


def material(actor, key):
    d = actor.doc
    refs = []
    for pixels in swatch(key):
        stream = io.BytesIO()
        Image.fromarray(pixels.clip(0, 255).astype("uint8")).save(
            stream, format="JPEG", quality=93, subsampling=0
        )
        d["images"].append(
            dict(bufferView=actor.buffer(stream.getvalue()), mimeType="image/jpeg")
        )
        d["textures"].append(dict(source=len(d["images"]) - 1))
        refs.append(dict(index=len(d["textures"]) - 1))
    d["materials"].append(
        dict(
            name="Knit." + key,
            doubleSided=True,
            normalTexture=refs[1],
            pbrMetallicRoughness=dict(
                baseColorTexture=refs[0], roughnessFactor=0.88, metallicFactor=0
            ),
        )
    )
    return len(d["materials"]) - 1
