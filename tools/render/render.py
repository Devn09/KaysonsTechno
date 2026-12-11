"""Runs rt on scene.bin and writes tone-mapped images.
usage: render.py scene.bin outdir width quality(spp) [name]"""
import os
import subprocess
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = np.array([0.0, -40.0, -58.0])
YAW, PITCH, DIST, FOV = np.radians(-31.0), np.radians(-7.0), 1750.0, 21.0
ASPECT = 0.80          # width / height of the frame


def camera():
    eye = TARGET + DIST * np.array([np.sin(YAW) * np.cos(PITCH), np.sin(PITCH), np.cos(YAW) * np.cos(PITCH)])
    return eye


def light(pos, size, colour, toward=TARGET):
    pos = np.array(pos, float)
    n = toward - pos; n /= np.linalg.norm(n)
    a = np.array([0, 1.0, 0]) if abs(n[1]) < 0.95 else np.array([1.0, 0, 0])
    u = np.cross(a, n); u /= np.linalg.norm(u)
    v = np.cross(u, n)
    if np.dot(np.cross(u, v), n) < 0:
        v = -v
    return "light %s %s %s %s\n" % tuple(" ".join("%.4f" % c for c in x) for x in (pos, u * size[0] / 2, v * size[1] / 2, colour))


def config(path, W, H, spp, xray):
    eye = camera()
    with open(path, "w") as f:
        f.write("size %d %d\nspp %d\nxray %d\nfov %.3f\n" % (W, H, spp, xray, FOV))
        f.write("eye %.3f %.3f %.3f\ntarget %.3f %.3f %.3f\nup 0 1 0\n" % (*eye, *TARGET))
        f.write("ao 70\n")
        if not xray:
            f.write("ambient 0.020 0.021 0.024\n")
            f.write(light((-1500, 1100, 1500), (1500, 1500), (5.6, 5.5, 5.3)))      # key, upper left front
            f.write(light((1700, 100, 900), (1200, 1800), (0.9, 1.0, 1.2)))            # fill, right
            f.write(light((1100, 1500, -700), (1600, 900), (7.0, 7.3, 8.0)))         # rim from behind above
            f.write(light((-1900, -700, -300), (700, 1700), (2.5, 0.36, 0.32)))          # low red edge light
            f.write("env -0.5 0.8 0.5 6 0.55 0.55 0.56\nenv 0.9 0.3 0.3 14 0.35 0.36 0.4\nenv -0.9 -0.2 -0.3 10 0.26 0.05 0.045\n")
        else:
            f.write("ambient 0.040 0.041 0.046\n")
            f.write(light((-1300, 900, 1600), (1500, 1500), (4.3, 4.2, 4.1)))
            f.write(light((1500, 300, 1300), (1300, 1500), (1.9, 2.0, 2.2)))
            f.write(light((300, 1700, 300), (1500, 900), (2.0, 2.05, 2.2)))
            f.write("env -0.5 0.8 0.5 6 0.5 0.5 0.5\nenv 0.9 0.3 0.3 14 0.3 0.3 0.33\n")
            f.write("ghost 0.006 0.5 2.7 0.80 0.86 1.0\n")


def tonemap(c, exposure):
    c = np.maximum(c * exposure, 0)
    a, b, cc, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    c = np.clip((c * (a * c + b)) / (c * (cc * c + d) + e), 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def render(scene, outdir, W, spp, xray, name, exposure=1.0):
    H = int(round(W / ASPECT))
    cfg = os.path.join(outdir, name + ".cfg"); raw = os.path.join(outdir, name + ".raw")
    config(cfg, W, H, spp, xray)
    subprocess.run([os.path.join(HERE, "rt"), scene, cfg, raw], check=True)
    img = np.fromfile(raw, np.float32).reshape(H, W, 4)
    os.remove(raw)
    alpha = np.clip(img[..., 3], 0, 1)
    rgb = img[..., :3] / np.maximum(alpha[..., None], 1e-4)
    out = np.dstack([tonemap(rgb, exposure), alpha])
    np.save(os.path.join(outdir, name + ".npy"), out.astype(np.float32))
    return out


def on_black(img):
    return (np.clip(img[..., :3] * img[..., 3:4], 0, 1) * 255 + 0.5).astype(np.uint8)


if __name__ == "__main__":
    scene, outdir, W, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    if len(sys.argv) > 5 and sys.argv[5] == "outside-only":
        os.makedirs(outdir, exist_ok=True)
        a = render(scene, outdir, W, spp, 0, "outside")
        Image.fromarray(on_black(a)).save(os.path.join(outdir, "outside.png"))
        sys.exit(0)
    os.makedirs(outdir, exist_ok=True)
    a = render(scene, outdir, W, spp, 0, "outside")
    b = render(scene, outdir, W, spp, 1, "inside")
    Image.fromarray(on_black(a)).save(os.path.join(outdir, "outside.png"))
    Image.fromarray(on_black(b)).save(os.path.join(outdir, "inside.png"))
    both = np.hstack([on_black(a), on_black(b)])
    Image.fromarray(both).save(os.path.join(outdir, "both.png"))
    print("saved", both.shape)
