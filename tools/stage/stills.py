"""Still pictures taken from the live stage: product pictures, the fallback pictures of the home page and of the process scenes.
Serve the site folder with stage-test.html and scene-test.html copied into it, then: KAYSONS_PORT=8772 python3 stills.py [name ...]"""
import asyncio, io, os, sys
from urllib.parse import quote
import numpy as np
from playwright.async_api import async_playwright
from PIL import Image, ImageFilter
OUT = os.environ.get("KAYSONS_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets")) + "/"
PORT = os.environ.get("KAYSONS_PORT", "8770")
JOBS = [  # file, W, H, query, quality: transparent pictures, the page puts the sky of the hour behind them
    ("products/group-enclosures.webp", 1800, 1125, "o=kjc&hour=dawn&yaw=-33&pitch=-9&rect=0.50,0.07,0.95,0.93", 84),
    ("products/group-gland.webp", 1800, 1125, "o=gland&hour=morning&e=0.42&yaw=-30&pitch=17&rect=0.40,0.14,0.97,0.80", 84),
    ("products/group-plug.webp", 1800, 1125, "o=plug&hour=noon&e=0.45&yaw=-46&pitch=-8&rect=0.45,0.08,0.96,0.88", 84),
    ("products/group-operators.webp", 1800, 1125, "o=operators&hour=afternoon&yaw=-34&pitch=-9&rect=0.50,0.09,0.94,0.90", 84),
    ("products/group-head.webp", 1800, 1125, "o=head&hour=dusk&e=0.6&yaw=-30&pitch=13&rect=0.48,0.06,0.95,0.92", 84),
    ("products/sheet-enclosure.webp", 1600, 1100, "o=kjc&hour=dawn&yaw=-30&pitch=-8&rect=0.24,0.07,0.76,0.93", 84),
    ("products/sheet-gland.webp", 1600, 1100, "o=gland&hour=morning&e=0.36&yaw=-30&pitch=17&rect=0.12,0.14,0.88,0.86", 84),
    ("products/sheet-plug.webp", 1600, 1100, "o=plug&hour=noon&e=0.4&yaw=-46&pitch=-8&rect=0.055,0.10,0.775,0.90", 84),
    ("products/sheet-operators.webp", 1600, 1100, "o=operators&hour=afternoon&yaw=-34&pitch=-9&rect=0.24,0.09,0.76,0.91", 84),
    ("products/sheet-head.webp", 1600, 1100, "o=head&hour=dusk&e=0.55&yaw=-28&pitch=12&rect=0.27,0.05,0.73,0.95", 84),
    ("hero/kjc-outside.webp", 1500, 1875, "o=kjc&hour=night&yaw=-26&pitch=-8&rect=0.03,0.03,0.97,0.97", 86),
    ("hero/kjc-apart.webp", 1400, 1000, "o=kjc&hour=night&e=1&yaw=-54&pitch=-13&rect=0.03,0.03,0.97,0.97", 84)]
SKY = {"night": "#243039,#172027 52%,#10171c", "dusk": "#28333f,#404353 52%,#62504f", "morning": "#b1bfc7,#c8d1d4 52%,#d9d9d4", "noon": "#cbd4d7,#dde1df 52%,#e2e2dd"}
SCENES = [("design", 4.4, "night"), ("cast", 2.8, "dusk"), ("machine", 6.4, "morning"), ("finish", 4.2, "noon"), ("test", 4.6, "morning")]
async def main(only):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--ignore-gpu-blocklist"])
        for name, W, H, qs, quality in JOBS:
            if only and not any(o in name for o in only): continue
            pg = await b.new_page(viewport={"width": W, "height": H})
            await pg.goto("http://localhost:" + PORT + "/stage-test.html?bg=0&" + qs)
            await pg.wait_for_function("window.DONE", timeout=240000)
            im = Image.open(io.BytesIO(await pg.screenshot(omit_background=True))).convert("RGBA"); await pg.close()
            if name.startswith("products"):          # a soft shadow falls behind and below
                sh = im.split()[3].filter(ImageFilter.GaussianBlur(30)).transform((W, H), Image.AFFINE, (1, 0, -14, 0, 1, -34)).point(lambda v: int(v * 0.30))
                under = Image.merge("RGBA", [Image.new("L", (W, H), v) for v in (10, 16, 22)] + [sh]); under.alpha_composite(im); im = under
            im.save(OUT + name, "WEBP", quality=quality, method=6)
            if "outside" in name: im.resize((900, 1125), Image.LANCZOS).save(OUT + "hero/kjc-outside-900.webp", "WEBP", quality=quality, method=6)
            print(name, im.size, os.path.getsize(OUT + name) // 1024, "KB", flush=True)
        for s, t, hour in SCENES:
            if only and s not in only: continue
            pg = await b.new_page(viewport={"width": 1280, "height": 860})
            await pg.goto(f"http://localhost:{PORT}/scene-test.html?s={s}&t={t}&ground=" + quote("linear-gradient(192deg," + SKY[hour] + ")"))
            await pg.wait_for_function("window.DONE", timeout=240000); await pg.wait_for_timeout(300)
            im = Image.open(io.BytesIO(await pg.screenshot())).convert("RGB"); await pg.close()
            im.save(OUT + f"process/{s}.webp", "WEBP", quality=84, method=6); print("process", s, os.path.getsize(OUT + f"process/{s}.webp") // 1024, "KB", flush=True)
        await b.close()
asyncio.run(main(sys.argv[1:]))
