"""run.py set out_dir_or_file W H spp noise u... | set dir W H spp noise N frames=N"""
import sys, time; sys.path.insert(0, "/home/claude/v13/scenes")
from kit import *; import sets, proc
a = sys.argv[1:]; name, out, W, H, spp, nz = a[0], a[1], int(a[2]), int(a[3]), int(a[4]), float(a[5]); port = H > W
sc = reset(); mats(); sets.more(); sets.CAM.clear(); f = getattr(sets, name, None) or getattr(proc, name); pose = f(portrait=True) if port else f()
if a[6].startswith("N"):
    n = int(a[6][1:]); os.makedirs(out, exist_ok=True); loop = len(a) > 7 and a[7] == "loop"; lo, hi = (float(q) for q in a[8].split(":")) if len(a) > 8 else (0, 1)
    for i in range(n):
        p = f"{out}/{i:03d}.png"
        if os.path.exists(p): continue
        t = time.time(); u = i / n if loop else i / (n - 1); pose(lo + (hi - lo) * u); shot(p, W, H, spp, nz); print("frame", name, i, round(time.time() - t, 1), flush=True)
else:
    for k, u in enumerate(a[6:]): t = time.time(); pose(float(u)); shot(out if len(a) == 7 else out.replace(".png", f"_{k}.png"), W, H, spp, nz); print("still", name, u, round(time.time() - t, 1), flush=True)
