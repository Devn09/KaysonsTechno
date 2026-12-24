"""Still pictures taken from the live stage: products page panels and the fallback picture of the parts."""
import asyncio, io, sys
import numpy as np
from playwright.async_api import async_playwright
from PIL import Image, ImageFilter
import os
OUT = os.environ.get("KAYSONS_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets")) + "/"
PORT = os.environ.get("KAYSONS_PORT", "8770")
JOBS = [  # file, W, H, query, background (None = keep transparent), quality
    ("products/group-enclosures.webp", 1800, 1125, "o=kjc&yaw=-33&pitch=-9&rect=0.50,0.07,0.95,0.93", "dark", 82),
    ("products/group-gland.webp", 1800, 1125, "o=gland&e=0.66&yaw=-24&pitch=13&rect=0.28,0.10,0.985,0.80", "dark", 82),
    ("products/group-plug.webp", 1800, 1125, "o=plug&e=0.6&yaw=-46&pitch=-8&rect=0.44,0.07,0.97,0.88", "dark", 82),
    ("products/group-operators.webp", 1800, 1125, "o=operators&e=0&yaw=-34&pitch=-9&rect=0.48,0.07,0.95,0.90", "dark", 82),
    ("products/group-head.webp", 1800, 1125, "o=head&e=0.78&yaw=-30&pitch=13&rect=0.47,0.05,0.95,0.93", "dark", 82),
    # range sheets on the products page: the product in the middle of the picture
    ("products/sheet-enclosure.webp", 1600, 1100, "o=kjc&yaw=-30&pitch=-8&rect=0.24,0.07,0.76,0.93", "dark", 84),
    ("products/sheet-gland.webp", 1600, 1100, "o=gland&e=0.5&yaw=-24&pitch=13&rect=0.10,0.16,0.90,0.84", "dark", 84),
    ("products/sheet-plug.webp", 1600, 1100, "o=plug&e=0.5&yaw=-46&pitch=-8&rect=0.055,0.10,0.775,0.90", "dark", 84),
    ("products/sheet-operators.webp", 1600, 1100, "o=operators&yaw=-34&pitch=-9&rect=0.22,0.08,0.78,0.92", "dark", 84),
    ("products/sheet-head.webp", 1600, 1100, "o=head&e=0.7&yaw=-28&pitch=12&rect=0.27,0.05,0.73,0.95", "dark", 84),
    ("hero/kjc-apart.webp", 1400, 1000, "o=kjc&e=1&yaw=-56&pitch=-13&rect=0.03,0.03,0.97,0.97", None, 84),
    # about page, process steps: shown where the live viewer cannot run
    ("process/design.webp", 1200, 900, "o=kjc&x=1&yaw=-28&pitch=-8&rect=0.05,0.05,0.95,0.95", None, 84),
    ("process/cast.webp", 1200, 900, "o=kjc&heat=0.27&raw=1&yaw=-30&pitch=-8&rect=0.05,0.05,0.95,0.95", None, 84),
    ("process/finish.webp", 1200, 900, "o=kjc&yaw=38&pitch=-6&rect=0.05,0.05,0.95,0.95", None, 84),
    ("process/test.webp", 1200, 900, "o=kjc&yaw=-8&pitch=-4&rect=0.05,0.05,0.95,0.95", None, 84),
]
def backdrop(W, H, cx, cy):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - cx * W) / (W * 0.52)) ** 2 + ((y - cy * H) / (H * 0.62)) ** 2)
    g = np.clip(1 - d, 0, 1) ** 1.6
    base = np.array([8, 6, 5], np.float32) + g[..., None] * np.array([52, 36, 27], np.float32)
    base += np.random.default_rng(7).normal(0, 0.8, base.shape).astype(np.float32)
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")
async def main(only):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--ignore-gpu-blocklist"])
        for name, W, H, qs, bg, quality in JOBS:
            if only and not any(o in name for o in only): continue
            pg = await b.new_page(viewport={"width": W, "height": H})
            await pg.goto("http://localhost:" + PORT + "/stage-test.html?bg=0&" + qs)
            await pg.wait_for_function("window.DONE", timeout=240000)
            im = Image.open(io.BytesIO(await pg.screenshot(omit_background=True))).convert("RGBA")
            await pg.close()
            if bg:
                r = [float(v) for v in qs.split("rect=")[1].split(",")]
                back = backdrop(W, H, (r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
                a = np.asarray(im.split()[3]).astype(np.float32) / 255
                sh = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(38))
                shadow = Image.new("RGB", (W, H), (0, 0, 0))
                back = Image.composite(shadow, back, Image.eval(sh, lambda v: int(v * 0.5)).transform((W, H), Image.AFFINE, (1, 0, -18, 0, 1, -30)))
                back.paste(im, (0, 0), im)
                back.save(OUT + name, "WEBP", quality=quality, method=6)
            else:
                im.save(OUT + name, "WEBP", quality=quality, method=6)
            print(name, im.size, os.path.getsize(OUT + name) // 1024, "KB", flush=True)
        await b.close()
asyncio.run(main(sys.argv[1:]))
