#!/usr/bin/env python3
"""Free cross-section for the I2C wires between the centre ToF board and the camera/XIAO corner.

For several x stations along the front bar it finds the (y, z) point with the largest distance to the housing
surfaces and to the compact original parts (cables etc.; large frame-skin sheets excluded, as in build_tof_mount.py).
A value of >= 1 mm means a 4-wire AWG30 bundle (about 1.5 mm across) passes there.

    python design/v0.5-tof/check_wire_route.py --reference reference_assembly.npz
"""
import argparse
import numpy as np
import trimesh
from scipy.spatial import cKDTree
from pathlib import Path

V04 = Path(__file__).resolve().parent.parent / "v0.4"
ap = argparse.ArgumentParser(); ap.add_argument("--reference", required=True); a = ap.parse_args()
lo = trimesh.load(V04 / "housing_lower.stl", force="mesh"); up = trimesh.load(V04 / "housing_upper.stl", force="mesh")
R = np.load(a.reference); v, f, cid = R["v"], R["f"], R["cid"]
skins = {1, 4, 5, 7, 10, 11}
compact = [k for k in np.unique(cid) if k not in skins and (v[cid == k].max(0) - v[cid == k].min(0)).max() < 60]
cf = cid[f[:, 0]]
m = trimesh.Trimesh(v, f[np.isin(cf, compact)], process=False)
tc = m.triangles_center
sel = (tc[:, 1] < -40) & (tc[:, 0] < -8) & (tc[:, 0] > -82) & (tc[:, 2] > -4) & (tc[:, 2] < 13)
parts = trimesh.sample.sample_surface(trimesh.Trimesh(m.vertices, m.faces[sel], process=False), 500000, seed=1)[0]
sh = trimesh.sample.sample_surface(trimesh.util.concatenate([lo, up]), 800000, seed=2)[0]
sh = sh[(sh[:, 1] < -40) & (sh[:, 0] < -8) & (sh[:, 0] > -82)]
tree = cKDTree(np.vstack([parts, sh]))
S = trimesh.util.concatenate([lo, up])
ys, zs = np.arange(-53.0, -46.0, 0.25), np.arange(0.5, 10.6, 0.25)
print("x_mm  free_radius_mm  best_y  best_z")
for x in (-9, -12, -16, -20, -25, -30, -35, -40, -45, -50, -55, -60, -64, -68, -72, -76):
    G = np.array([[x, y, z] for y in ys for z in zs])
    d, _ = tree.query(G)
    # points inside housing wall material are not usable
    inside = S.contains(G)
    d = np.where(inside, 0, d)
    i = int(d.argmax())
    print(f"{x:5d}  {d[i]:6.2f}          {G[i][1]:6.2f}  {G[i][2]:5.2f}")
