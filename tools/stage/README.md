# Models for the live stage

These scripts are not needed to run the site. They made the files in `assets/models/` and can make them again.

1. Build the light baker once: `gcc -O3 -march=native -ffast-math -fopenmp ao.c -o ao -lm`
2. Build the models: `python3 -I webmodel.py "KJC H.step" out` writes `kjc.k3d`, `gland.k3d`, `plug.k3d`, `operators.k3d`, `head.k3d` and `tools.k3d` (the equipment of the process scenes). The gland is first converted with `step_to_npz.py M20B.step m20b_fine.npz 0.05 0.22` and `... m20b_coarse.npz 0.16 0.45`. It uses `step.py`, `tess.py` and `scene.py` from `../render`. Needs Python 3 with numpy and scipy.
3. Wrap each file for the site with `wrap.py`: the site loads `assets/models/<name>.js`, which is one line, `window.__k3d&&window.__k3d("<name>","<the .k3d file in base64>");`. Loading the model as a script is what lets the page work when opened from a folder as well as from the web server.

`stage-test.html` shows one model with fixed settings (copy it next to `stage.js` and serve the folder): `stage-test.html?o=kjc&e=1&yaw=-56&pitch=-13` shows the enclosure taken apart. `stills.py` takes the product pictures from that page with a headless browser.

A model file holds: the header (groups with their direction, travel and timing; materials; label anchor points), then 12 bytes a vertex (position, two baked light values, normal), then 16-bit indices. `python3 -I webmodel.py "KJC H.step" out family` builds the still-only line-up of sizes A to H; the other STEP files must be in the same folder.

`scene-test.html` shows one process scene at one moment: `scene-test.html?s=cast&t=3`.
