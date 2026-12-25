"""dumps the built parts (interior, plug, process equipment) as fine meshes for the renderer"""
import sys, os, numpy as np
sys.path.insert(0, "/home/claude/v12/site/tools/stage"); sys.path.insert(0, "/home/claude/v12/site/tools/render"); os.chdir("/home/claude/v12/site/tools/stage")
import scene
_r, _t = scene.revolve, scene.tube
def revolve(mesh, mat, base, axis, profile, n=48, sides=None, rot=0.0): return _r(mesh, mat, base, axis, profile, n=max(24, n * 3), sides=sides, rot=rot)
def tube(mesh, mat, pts, r, n=10): return _t(mesh, mat, pts, r, n=n * 3)
scene.revolve, scene.tube = revolve, tube
import webmodel as W
W.revolve, W.tube = revolve, tube
names = {v: k for k, v in W.MAT_ID.items()}
def save(f, groups):
    out = {}
    for g in groups:
        k = g.meta["name"]
        if not g.mesh.P or k == "bolt": continue
        P, N, M = g.mesh.arrays()
        for m in np.unique(M): out[f"{k}|{names[m]}|P"] = P[M == m]; out[f"{k}|{names[m]}|N"] = N[M == m]
    np.savez("/home/claude/v13/cad/" + f + ".npz", **out); print(f, sorted({k.rsplit('|', 1)[0] for k in out}))
g, _ = W.kjc("/home/claude/v8/in/step/Step Files/KJC H.step"); save("inside", [x for x in g if x.meta["name"] in ("plate",)] + [x for x in g if x.meta["name"] == "devices"])
g, _ = W.plug(); save("plug", g)
g, _ = W.tools(); save("tools", g)
