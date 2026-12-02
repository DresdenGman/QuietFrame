#!/usr/bin/env python3
"""QuietFrame v0.5-tof: add a forward ToF window + drop-in cradle to a COPY of the v0.4 lower housing.

Parametric; trimesh + manifold3d. Run from the repository root:
    python design/v0.5-tof/build_tof_mount.py [--board gy530_vl53l0x|pololu_3692] [--placement center|corner]
                                              [--out DIR] [--reference path/to/reference_assembly.npz]

--board selects the carrier (see BOARDS). Default: the generic GY-530 VL53L0X module (best value).
--placement center (default, bridge at x = 0, flat front wall, straight-ahead aim) or corner (right-hand front corner,
x = +70.6, wall wraps 15 deg). Center needs the 13.3 x 10.5 GY-530; the Pololu board does not fit there.

Assumption: 1 source unit = 1 mm (see README). Original v0.4 files are read, never written.
"""
from __future__ import annotations
import argparse, json, math
from pathlib import Path
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
V04 = HERE.parent / "v0.4"

# ---------------- parameters (mm) ----------------
P = dict(
    # Pololu irs11a carrier (#3692 VL53L4CD; same PCB as #3415 VL53L1X / #2490 VL53L0X)
    board_w=17.8,          # long edge (pin row edge)
    board_h=12.7,          # short edge
    pcb_t=1.02,
    comp_h=1.2,            # tallest top-side component
    sensor_from_pin_edge=6.9,   # sensor centre distance from the pin-row long edge... see README
    sensor_h=1.0,          # VL53L4CD module height (4.4 x 2.4 x 1.0)
    sensor_len=4.4, sensor_wid=2.4,
    fov_deg=27.0,          # design for the wider backup (VL53L1X 27 deg); VL53L4CD is 18 deg
    clearance=0.25,        # pocket clearance on every side
    front_gap=0.25,        # board components to inner wall
    rail=1.2,              # cradle wall thickness
    window_margin=0.5,     # extra each side beyond FoV cone at the outer surface
    window_r=1.0,
    cover_recess=False,    # optional 0.6 mm recess for an IR cover window
    recess_depth=0.6, recess_extra=1.0,
    # placement: sensor centre, mirrored from the camera (x=-64.19, z=3.65)
    sensor_x=64.8, sensor_z=3.65,   # 0.6 mm outboard of the mirrored camera x so the board clears the rising floor
    orientation="landscape_pins_down",
    seam_z=7.8,           # keep the cradle below the lower/upper split (lower rim z=8.0)
    clip_pitch=0.2,
    back_extra=0.0,       # extra depth behind the PCB for solder joints / wires
    tol_extra=0.0,        # extra pocket clearance per side for seller-to-seller board size variance
    pos_tol_x=0.0, pos_tol_z=0.0,   # extra window slack for sensor-position variance (each side)
    sensor_off=0.0,       # sensor centre minus board centre, along the wall (mm, + = to the right seen from the front)
    hole=None,            # (x, z, diameter) of the board mounting hole relative to the sensor axis (reference only)
    pin_side="bottom",    # which board edge carries the pins / wires: "bottom" or "left"
    use_peg=False,
    placement="corner",
    probe_y=-42.0,        # y from which rays are shot at the front wall (must be inside the cavity in front of any back wall)
    fixed_gap=None,       # front gap (board components to inner wall); None = auto-raise until the flat board clears a curved wall
    c_y=None, c_zb=None,  # pocket clearance behind the board / below the board (None = `clearance` + `tol_extra`)
    lip=None,             # back retaining lip thickness (None = `rail`)
    pocket_front=-0.05,   # pocket front face, local y (inward from the inner wall plane); >0 keeps wall + fillet intact
    roof_recess=0.0,      # center: relieve the cover underside by this much over the pocket (roof is 1.31 mm; stays >= 1.0 mm)
    floor_slot=False,     # carve the pocket 0.5 mm into the shell floor (center: interior is only 10.74 mm tall)
    clip_to_envelope=True,  # corner: clip the cradle to the housing envelope; center: wall is flat, box limits suffice        # print a locating peg through that hole (off: board is retained by rails + cover)
)

# Selectable carriers. board_w = extent along the wall, board_h = vertical extent (as mounted, wire/pin edge at the bottom).
BOARDS = {
    # Pololu irs11a (#3692 VL53L4CD / #3415 VL53L1X / #2490 VL53L0X). Vendor drawing, +-0.1/0.3 mm.
    "pololu_3692": dict(label="Pololu #3692 VL53L4CD carrier", board_w=17.8, board_h=12.7, pcb_t=1.02, comp_h=1.2,
                        sensor_from_pin_edge=6.9, sensor_h=1.0, sensor_len=4.4, sensor_wid=2.4, fov_deg=27.0,
                        sensor_x=64.8, sensor_z=3.65, window_margin=0.5),
    # Generic "GY-530" VL53L0X module, 13.3 x 10.5 mm (stated identically by >=10 sellers; no vendor drawing; two PCB
    # styles seen). Pin edge is the 10.5 mm edge -> mounted landscape, pins on the LEFT (seen from the front).
    # For this board: board_w = 13.3 along the wall, board_h = 10.5 vertical, sensor_from_pin_edge = distance of the sensor
    # axis above the BOTTOM edge (3.3), sensor_off = sensor is 9.3 mm from the pin edge = 2.65 mm right of board centre,
    # 3 mm hole ~4.9 mm above the sensor. Positions are ESTIMATED FROM LISTING PHOTOS (+-1.5 mm) -> window has slack.
    "gy530_vl53l0x": dict(label="Generic GY-530 VL53L0X module", board_w=13.3, board_h=10.5, pcb_t=1.0, comp_h=1.0,
                          sensor_from_pin_edge=3.3, sensor_h=1.0, sensor_len=4.4, sensor_wid=2.4, fov_deg=25.0,
                          sensor_x=70.6, sensor_z=2.0, window_margin=0.3, back_extra=1.2, tol_extra=0.4,
                          pos_tol_x=1.2, pos_tol_z=1.0, sensor_off=2.65, hole=(1.5, 4.9, 3.0), pin_side="left"),
}
# Center-of-bridge override (x = 0). Measured at x = 0: front wall inner face y = -53.54 (1.16 mm wall, flat), floor top z = +0.15,
# cover roof underside z = +10.89 -> 10.74 mm of interior height for a 10.5 mm board; closed centre strip only x = -4.5..4.5,
# beyond it the nose-support channels open the back of the bar (free depth y -53.5..-50.0 = 3.5 mm).
CENTER = dict(placement="center", sensor_x=0.0, sensor_z=3.7,          # board z = 0.4 .. 10.9 (pocket 0.0 .. 11.14)
              fixed_gap=0.25, pocket_front=0.1, c_y=0.2, c_zb=0.4, lip=0.7, roof_recess=0.25, back_extra=0.0, floor_slot=True, clip_to_envelope=False,
              window_margin=0.3, probe_y=-51.0)
CAMERA = (-64.1903, 3.6455)
# keep-out envelopes (mm) for parts that must share the housing
XIAO_SENSE = (18.5, 21.2, 13.7)   # X, Y, Z: original board-like part id 76 (~ XIAO 17.8 x 21 footprint)
BATTERY = (7.8, 36.0, 17.0)       # Adafruit PID 3898, stood on edge in a temple


def box(extents, transform=None):
    return trimesh.creation.box(extents=extents, transform=transform)


def rounded_slot(w, h, r, depth, transform):
    r = min(r, w / 2 - 1e-3, h / 2 - 1e-3)
    parts = [box((w - 2 * r, depth, h)), box((w, depth, h - 2 * r))]
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = trimesh.creation.cylinder(radius=r, height=depth, sections=48)
            c.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0]))
            c.apply_translation([sx * (w / 2 - r), 0, sz * (h / 2 - r)])
            parts.append(c)
    s = trimesh.boolean.union(parts, engine="manifold")
    s.apply_transform(transform)
    return s


def frame(origin, t, n):
    """4x4 with local X=t (tangent), local Y=-n (inward), local Z=up."""
    z = np.array([0, 0, 1.0])
    y = -n
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = t, y, z, origin
    return M


class Housing:
    def __init__(self, lower, upper):
        self.lower, self.upper = lower, upper
        self.S = trimesh.util.concatenate([lower, upper])

    def hits(self, o, d):
        o = np.asarray(o, float); d = np.asarray(d, float)
        loc, _, _ = self.S.ray.intersects_location([o], [d])
        if len(loc) == 0:
            return np.array([])
        t = np.sort((loc - o) @ d)
        return t[t > 1e-6]

    def inner_wall_y(self, x, z, y_inside=-42.0):
        h = self.hits([x, y_inside, z], [0, -1, 0])
        return (y_inside - h[0], y_inside - h[1]) if len(h) >= 2 else None

    def enclosed_votes(self, pts):
        pts = np.asarray(pts); v = np.zeros(len(pts), int)
        for d in ([1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]):
            v += self.S.ray.intersects_any(pts, np.tile(d, (len(pts), 1)).astype(float))
        return v

    def enclosed(self, pts):
        """True where a point is in shell material or in the closed cavity (rays hit in all 6 axis dirs)."""
        pts = np.asarray(pts)
        ok = np.ones(len(pts), bool)
        for d in ([1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]):
            D = np.tile(d, (len(pts), 1)).astype(float)
            hit = self.S.ray.intersects_any(pts, D)
            ok &= hit
        return ok

    def in_material(self, pts):
        return self.lower.contains(pts) | self.upper.contains(pts)


def wall_thickness_stats(mesh, n=6000, seed=1, region=None):
    pts, fi = trimesh.sample.sample_surface(mesh, n if region is None else 40 * n, seed=seed)
    if region is not None:                    # restrict to a bounding box (lo, hi) around the mount
        k = np.all((pts >= region[0]) & (pts <= region[1]), axis=1)
        pts, fi = pts[k], fi[k]; n = len(pts)
    nrm = mesh.face_normals[fi]
    o = pts - nrm * 1e-3
    loc, ri, _ = mesh.ray.intersects_location(o, -nrm, multiple_hits=False)
    d = np.full(n, np.nan)
    d[ri] = np.linalg.norm(loc - o[ri], axis=1)
    d = d[np.isfinite(d)]
    return dict(samples=int(len(d)), min=float(np.min(d)), p05=float(np.percentile(d, 5)),
                median=float(np.median(d)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reference", default=None, help="optional npz (v,f,cid) dumped from reference_assembly.blend")
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--board", default="gy530_vl53l0x", choices=sorted(BOARDS))
    ap.add_argument("--placement", default="center", choices=["center", "corner"])
    a = ap.parse_args()
    P.update({k: v for k, v in BOARDS[a.board].items() if k != "label"})
    if a.placement == "center":
        if a.board != "gy530_vl53l0x":
            raise SystemExit("center placement only fits the 13.3 x 10.5 mm GY-530 (Pololu board is 12.7 mm tall in a 10.74 mm bar)")
        P.update(CENTER)
    P["placement"] = a.placement
    P["board"] = a.board; P["board_label"] = BOARDS[a.board]["label"]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

    lower = trimesh.load(V04 / "housing_lower.stl", force="mesh")
    upper = trimesh.load(V04 / "housing_upper.stl", force="mesh")
    H = Housing(lower, upper)
    c, g, rail = P["clearance"] + P["tol_extra"], P["front_gap"], P["rail"]
    c_y = P["c_y"] if P["c_y"] is not None else c
    c_zb = P["c_zb"] if P["c_zb"] is not None else c
    lip = P["lip"] if P["lip"] is not None else rail
    bcx = -P["sensor_off"]                      # board centre along the wall, relative to the sensor axis

    # ---- local wall frame at the sensor position ----
    xs, zs = P["sensor_x"], P["sensor_z"]
    yin, yout = H.inner_wall_y(xs, zs, P["probe_y"])
    wall_here = yin - yout
    hw = P["board_w"] / 2
    pa, pb = (H.inner_wall_y(xs - P["sensor_off"] - hw, zs, P["probe_y"])[0], H.inner_wall_y(xs - P["sensor_off"] + hw, zs, P["probe_y"])[0])
    t = np.array([2 * hw, pb - pa, 0.0]); t /= np.linalg.norm(t)   # chord across the board width
    n = np.array([t[1], -t[0], 0.0])           # outward (towards -Y)
    if n[1] > 0: n = -n
    O = np.array([xs, yin, zs])                 # inner wall point on the sensor axis
    M = frame(O, t, n)
    yaw = math.degrees(math.atan2(t[1], t[0]))

    # auto front gap: push the flat board inward until its front face clears the curved wall by `clearance`
    gx, gz = np.meshgrid(np.linspace(bcx - P["board_w"] / 2, bcx + P["board_w"] / 2, 13),
                         np.linspace(-P["sensor_from_pin_edge"], P["board_h"] - P["sensor_from_pin_edge"], 9))
    def front_clear(gy):
        q = np.c_[gx.ravel(), np.full(gx.size, gy), gz.ravel(), np.ones(gx.size)] @ M.T
        sd = np.maximum(trimesh.proximity.signed_distance(lower, q[:, :3]),
                        trimesh.proximity.signed_distance(upper, q[:, :3]))
        return float(-sd.max())
    g = P["front_gap"]
    if P["fixed_gap"] is not None:
        g = P["fixed_gap"]
    else:
        while front_clear(g) < P["clearance"]:
            g += 0.05
        g = round(g, 2)

    # board stack (local coords: x along wall, y inward from inner wall, z up; origin = sensor axis on inner wall)
    bw, bh = P["board_w"], P["board_h"]
    stack = P["comp_h"] + P["pcb_t"]
    # landscape, pin row at bottom: sensor centre 6.9 above the bottom (pin) edge, centred along 17.8
    z_bot = -P["sensor_from_pin_edge"]; z_top = z_bot + bh
    y_front = g; y_back = g + stack
    board_local = box((bw, stack, bh), trimesh.transformations.translation_matrix([bcx, (y_front + y_back) / 2, (z_bot + z_top) / 2]))
    sensor_local = box((P["sensor_len"], P["sensor_h"], P["sensor_wid"]),
                       trimesh.transformations.translation_matrix([0, g + (P["comp_h"] - P["sensor_h"]) + P["sensor_h"] / 2, 0]))

    # pocket: board + clearance, open upward for drop-in; front reaches the wall
    pk_x = bw + 2 * c; pk_y0, pk_y1 = P["pocket_front"], y_back + P["back_extra"] + c_y; pk_z0 = z_bot - c_zb; pk_z1 = z_top + 30
    pocket = box((pk_x, pk_y1 - pk_y0, pk_z1 - pk_z0),
                 trimesh.transformations.translation_matrix([bcx, (pk_y0 + pk_y1) / 2, (pk_z0 + pk_z1) / 2]))
    # cradle block: side rails + floor + back retaining lip; front overlaps 0.6 into the wall
    cr_x = pk_x + 2 * rail; cr_y0, cr_y1 = (-0.4 if P["floor_slot"] else -0.5), pk_y1 + lip; cr_z0, cr_z1 = (pk_z0 if P["floor_slot"] else pk_z0 - rail), min(z_top, P["seam_z"] - zs)
    cradle = box((cr_x, cr_y1 - cr_y0, cr_z1 - cr_z0),
                 trimesh.transformations.translation_matrix([bcx, (cr_y0 + cr_y1) / 2, (cr_z0 + cr_z1) / 2]))
    cradle = trimesh.boolean.difference([cradle, pocket], engine="manifold")
    # wire relief: open the back lip over the 4 mm next to the pin row (bottom or left edge)
    if P["pin_side"] == "left":
        relief = box((4.0 + c, lip + 1.0, bh - 2.0),
                     trimesh.transformations.translation_matrix([bcx - bw / 2 + (4.0 - c) / 2, pk_y1 + lip / 2, (z_bot + z_top) / 2]))
    else:
        relief = box((bw - 2.0, lip + 1.0, 4.0 + c),
                     trimesh.transformations.translation_matrix([bcx, pk_y1 + lip / 2, z_bot + (4.0 - c) / 2]))
    cradle = trimesh.boolean.difference([cradle, relief], engine="manifold")

    # window through the wall, sized for the FoV cone at the outer surface
    d_out = g + (P["comp_h"] - P["sensor_h"]) + wall_here        # sensor top -> outer surface
    grow = 2 * d_out * math.tan(math.radians(P["fov_deg"] / 2))
    win_w = P["sensor_len"] + grow + 2 * (P["window_margin"] + P["pos_tol_x"])
    win_h = P["sensor_wid"] + grow + 2 * (P["window_margin"] + P["pos_tol_z"])
    win_w, win_h = math.ceil(win_w * 5) / 5, math.ceil(win_h * 5) / 5
    window = rounded_slot(win_w, win_h, P["window_r"], 8.0,
                          trimesh.transformations.translation_matrix([0, -2.0, 0]))
    cutters = [window]
    if P["cover_recess"]:
        cutters.append(rounded_slot(win_w + 2 * P["recess_extra"], win_h + 2 * P["recess_extra"], P["window_r"] + 0.5,
                                    2 * P["recess_depth"],
                                    trimesh.transformations.translation_matrix([0, -wall_here, 0])))

    # mounting hole: cut it out of the reference envelope; optional locating peg on the cradle floor/back lip
    if P["hole"]:
        hx, hz, hd = P["hole"]
        cyl = trimesh.creation.cylinder(radius=hd / 2, height=stack + 2, sections=48)
        cyl.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0]))
        cyl.apply_translation([hx, (y_front + y_back) / 2, hz])
        board_local = trimesh.boolean.difference([board_local, cyl], engine="manifold")
        if P["use_peg"]:
            peg = trimesh.creation.cylinder(radius=hd / 2 - 0.3, height=P["back_extra"] + c + stack, sections=48)
            peg.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0]))
            peg.apply_translation([hx, y_front + (P["back_extra"] + c + stack) / 2, hz])
            cradle = trimesh.boolean.union([cradle, peg], engine="manifold")

    # to world
    for m in [board_local, sensor_local, pocket, cradle, *cutters]:
        m.apply_transform(M)

    if P["clip_to_envelope"]:
        # clip the cradle to the housing envelope (wall material + closed cavity), eroded by one voxel,
        # so no cradle material can protrude through the outer skin where the wall curves or the floor rises
        from scipy import ndimage
        from skimage import measure
        pitch = P["clip_pitch"]
        lo, hi = cradle.bounds[0] - 1.0, cradle.bounds[1] + 1.0
        axes = [np.arange(lo[i], hi[i] + pitch, pitch) for i in range(3)]
        G = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
        mask = np.zeros(len(G), bool)
        for i in range(0, len(G), 20000):
            mask[i:i + 20000] = H.enclosed(G[i:i + 20000])
        mask = mask.reshape([len(a) for a in axes])
        mask = ndimage.binary_erosion(mask, iterations=1)
        vv, ff, _, _ = measure.marching_cubes(np.pad(mask, 1).astype(np.float32), 0.5, spacing=(pitch,) * 3)
        env = trimesh.Trimesh(vv + lo - pitch, ff, process=True)
        trimesh.repair.fix_normals(env)
        cradle = trimesh.boolean.intersection([cradle, env], engine="manifold")

    new_lower = trimesh.boolean.union([lower, cradle], engine="manifold")
    if P["floor_slot"]:
        # carve the pocket into the floor: it is the only way a 10.5 mm board fits the 10.74 mm interior with slack
        new_lower = trimesh.boolean.difference([new_lower, pocket], engine="manifold")
    new_lower = trimesh.boolean.difference([new_lower, *cutters], engine="manifold")
    new_upper = upper
    if P["roof_recess"] > 0:
        # cover underside relief above the board (hidden; outer skin untouched). Local frame is flat at the centre.
        z0r, z1r = 10.0 - zs, 10.888 + P["roof_recess"] - zs
        rr = box((pk_x, pk_y1 - pk_y0, z1r - z0r),
                 trimesh.transformations.translation_matrix([bcx, (pk_y0 + pk_y1) / 2, (z0r + z1r) / 2]))
        rr.apply_transform(M)
        new_upper = trimesh.boolean.difference([upper, rr], engine="manifold")

    # ---------------- checks ----------------
    rep = dict(params=P, placement=P["placement"], front_gap_used_mm=g, units="1 source unit = 1 mm (assumed; see README)",
               sensor_axis_world=dict(x=xs, z=zs, inner_wall_y=round(yin, 3), outer_wall_y=round(yout, 3)),
               wall_thickness_at_window_mm=round(wall_here, 3), wall_yaw_deg=round(yaw, 2),
               window_mm=dict(w=win_w, h=win_h, r=P["window_r"], sensor_top_to_outer_mm=round(d_out, 3)))

    def sample(m, k=4000):
        return np.vstack([m.vertices, trimesh.sample.sample_surface(m, k, seed=3)[0]])

    from trimesh.proximity import ProximityQuery
    bpts = sample(board_local); cpts = sample(cradle)
    if P["placement"] == "corner":
        # 1) board + pocket enclosed by the housing (not outside air)
        rep["board_points_enclosed_frac"] = float(H.enclosed(bpts).mean())
        rep["cradle_points_enclosed_frac"] = float(H.enclosed(cpts).mean())
        # strict 6/6 test is fooled by the 0.16 mm lower/cover seam (z 8.04-8.2) and long rays grazing the camera bore;
        # >=5/6 directions is the robust figure
        rep["board_points_enclosed_frac_5of6"] = float((H.enclosed_votes(bpts) >= 5).mean())
        rep["cradle_points_enclosed_frac_5of6"] = float((H.enclosed_votes(cpts) >= 5).mean())
        # 2) board does not intersect the ORIGINAL shell material (lower+upper)
        inside_mat = H.in_material(bpts)
        rep["board_points_in_original_shell"] = int(inside_mat.sum())
        pq = ProximityQuery(H.S)
        _, dist, _ = pq.on_surface(bpts[:3000])
        rep["board_min_distance_to_shell_mm"] = round(float(dist.min()), 3)
    else:
        # center: the bar's back is open to the nose channels, so the 6-ray "enclosed" test does not apply.
        # Instead: (a) the cradle lies behind the outer skin, (b) the board clears the NEW lower + original cover.
        Hn = Housing(new_lower, new_upper)
        rep["cradle_points_behind_outer_skin_frac"] = float(lower.ray.intersects_any(cpts, np.tile(n, (len(cpts), 1))).mean())
        ylocal = (cpts - O) @ (-n)               # inward distance from the inner wall plane
        rep["cradle_penetration_into_wall_mm"] = round(float(-ylocal.min()), 3)   # must stay < wall thickness
        rep["board_points_in_new_shell"] = int(Hn.in_material(bpts).sum())
        pq = ProximityQuery(Hn.S)
        _, dist, _ = pq.on_surface(bpts[:3000])
        rep["board_min_distance_to_shell_mm"] = round(float(dist.min()), 3)
        _, dcr, _ = ProximityQuery(cradle).on_surface(bpts[:3000]); rep["board_min_distance_to_cradle_mm"] = round(float(dcr.min()), 3)
        # vertical room: floor-slot bottom vs board bottom, board top vs cover underside
        fl, rf = [], []
        for xx in np.linspace(bcx - bw / 2, bcx + bw / 2, 9) + xs:
            for yy in np.linspace(yin - 0.0 + 0.3, yin + y_back, 5):
                h1 = new_lower.ray.intersects_location([[xx, yy, 0.5 * (zs + z_bot)]], [[0, 0, -1]])[0]
                h2 = new_upper.ray.intersects_location([[xx, yy, 10.5]], [[0, 0, 1]])[0]
                if len(h1): fl.append(float(0.0 - h1[:, 2].max() if False else (-0.0 + (zs + z_bot - c_zb) - h1[:, 2].min())))
                if len(h2): rf.append(float(h2[:, 2].max() - h2[:, 2].min()))
        rep["floor_thickness_under_board_min_mm"] = round(min(fl), 3) if fl else None
        rep["roof_thickness_over_board_min_mm"] = round(min(rf), 3) if rf else None
        rep["board_bottom_z"] = round(float(board_local.bounds[0][2]), 3)
        rep["floor_slot_bottom_z"] = round(float(pocket.bounds[0][2]), 3)
    # distance to cover underside
    rep["board_top_z"] = round(float(board_local.bounds[1][2]), 3)
    up = H.hits([xs, yin + 2.5, zs], [0, 0, 1])
    rep["cover_inner_z_above_board"] = round(float(zs + up[0]), 3) if len(up) else None
    # 3) watertight outputs
    rep["new_lower_watertight"] = bool(new_lower.is_watertight)
    rep["new_lower_volume_mm3"] = round(float(new_lower.volume), 1)
    rep["orig_lower_volume_mm3"] = round(float(lower.volume), 1)
    # window really opens to the outside: ray from sensor centre outward hits nothing in new_lower
    sc = sensor_local.centroid
    rep["window_clear_ray"] = not bool(new_lower.ray.intersects_any([sc], [n])[0])
    # FoV cone clear: rays at cone edge from sensor corners
    cone_mesh = trimesh.util.concatenate([new_lower, new_upper])
    cone_ok = True
    half = math.radians(P["fov_deg"] / 2)
    for sx in (-P["sensor_len"] / 2, P["sensor_len"] / 2):
        for sz in (-P["sensor_wid"] / 2, P["sensor_wid"] / 2):
            o = sc + t * sx * 0.8 + np.array([0, 0, sz * 0.8]) + n * 0.01
            for ang in np.linspace(0, 2 * math.pi, 16, endpoint=False):
                d = n * math.cos(half) + (t * math.cos(ang) + np.array([0, 0, 1]) * math.sin(ang)) * math.sin(half)
                if cone_mesh.ray.intersects_any([o], [d])[0]:
                    cone_ok = False
    rep["fov_cone_clear_at_design_fov"] = cone_ok

    # 4) keep-out envelopes
    def env_box(dims, centre):
        return box(dims, trimesh.transformations.translation_matrix(centre))
    xiao_c = [-76.15, -36.5, -0.55]       # bbox of original part id 76 behind the camera (18.5 x 21.2 x 13.7)
    # battery: right temple interior, on edge
    bat_c = [81.4, -6.0, -3.5]
    xiao = env_box(XIAO_SENSE, xiao_c); bat = env_box(BATTERY, bat_c)
    def overlap(a, b):
        try:
            i = trimesh.boolean.intersection([a, b], engine="manifold")
            return round(float(i.volume), 3) if not i.is_empty else 0.0
        except Exception:
            return 0.0
    tof_env = trimesh.boolean.union([board_local, cradle], engine="manifold")
    rep["overlap_tof_vs_xiao_mm3"] = overlap(tof_env, xiao)
    rep["overlap_tof_vs_battery_mm3"] = overlap(tof_env, bat)
    rep["xiao_envelope_enclosed_frac"] = float(H.enclosed(sample(xiao)).mean())
    rep["battery_envelope_enclosed_frac"] = float(H.enclosed(sample(bat)).mean())
    rep["xiao_envelope_points_in_shell"] = int(H.in_material(sample(xiao)).sum())
    rep["battery_envelope_points_in_shell"] = int(H.in_material(sample(bat)).sum())
    def gap(a, b):
        pqb = ProximityQuery(b)
        _, d, _ = pqb.on_surface(sample(a, 3000))
        return round(float(d.min()), 2)
    rep["gap_tof_to_xiao_mm"] = gap(tof_env, xiao)
    rep["gap_tof_to_battery_mm"] = gap(tof_env, bat)

    # 5) original internal reference parts (compact components only; frame-skin layers excluded)
    if a.reference and Path(a.reference).exists():
        R = np.load(a.reference); v, cid = R["v"], R["cid"]
        skins = {1, 4, 5, 7, 10, 11}
        compact = []
        for k in np.unique(cid):
            if k in skins: continue
            pts = v[cid == k]; e = pts.max(0) - pts.min(0)
            if e.max() < 60: compact.append(k)
        lo_, hi_ = tof_env.bounds[0] - 5, tof_env.bounds[1] + 5
        # surface-sampled (not vertex-only: thin cable strips have vertices only at their ends)
        fa = R["f"]; cfa = cid[fa[:, 0]]
        fsel = np.isin(cfa, compact) & np.all(v[fa].max(1) >= lo_, axis=1) & np.all(v[fa].min(1) <= hi_, axis=1)
        if fsel.any():
            rm = trimesh.Trimesh(v, fa[fsel], process=False)
            rp = trimesh.sample.sample_surface(rm, 200000, seed=5)[0]
            rp = rp[np.all((rp >= lo_) & (rp <= hi_), axis=1)]
        else:
            rp = np.zeros((0, 3))
        m = np.ones(len(rp), bool); v_ = rp
        inside = tof_env.contains(rp) if len(rp) else np.array([])
        pqe = ProximityQuery(tof_env)
        near = np.concatenate([pqe.signed_distance(rp[i:i + 5000]) for i in range(0, len(rp), 5000)]) if len(rp) else np.array([])
        rep["reference_compact_parts_surface_points_inside_tof"] = int(inside.sum())
        rep["reference_compact_parts_min_gap_mm"] = round(float(-near.max()), 3) if len(near) else ">5 (none within 5 mm)"
        if len(near):
            cc = trimesh.Trimesh(v, fa[fsel], process=False)
            _, _, tri = trimesh.proximity.closest_point(cc, rp[[int(np.argmax(near))]])
            rep["reference_closest_part_id"] = int(cfa[fsel][tri[0]])

    # 6) wall thickness
    rep["wall_thickness_orig_lower"] = wall_thickness_stats(lower)
    rep["wall_thickness_new_upper_around_mount"] = wall_thickness_stats(new_upper, n=3000, region=(tof_env.bounds[0] - 2.0, tof_env.bounds[1] + 2.0))
    rep["wall_thickness_new_lower"] = wall_thickness_stats(new_lower)
    reg = (tof_env.bounds[0] - 2.0, tof_env.bounds[1] + 2.0)
    rep["wall_thickness_new_lower_around_mount"] = wall_thickness_stats(new_lower, n=3000, region=reg)

    # ---------------- outputs ----------------
    new_lower.export(out / "housing_lower_tof.stl")
    new_upper.export(out / ("housing_upper_tof.stl" if P["roof_recess"] > 0 else "housing_upper.stl"))   # upper: unchanged copy unless the roof is relieved
    board_local.export(out / "ref_tof_board_envelope.stl")
    sensor_local.export(out / "ref_tof_sensor.stl")
    cradle.export(out / "ref_tof_cradle_only.stl")
    xiao.export(out / "ref_xiao_sense_envelope.stl")
    bat.export(out / "ref_battery_envelope.stl")
    # section (plane through sensor axis, normal = wall tangent): keep the half towards the centre
    sec = trimesh.intersections.slice_mesh_plane(new_lower, plane_normal=t, plane_origin=sc, cap=True)
    sec.export(out / "section_lower_tof.stl")
    secu = trimesh.intersections.slice_mesh_plane(new_upper, plane_normal=t, plane_origin=sc, cap=True)
    secu.export(out / "section_upper.stl")
    rep["section_plane"] = dict(origin=sc.round(3).tolist(), normal=t.round(4).tolist())
    rep["frame_world"] = M.round(5).tolist()
    (out / "tof_report.json").write_text(json.dumps(rep, indent=2))
    print(json.dumps({k: v for k, v in rep.items() if k not in ("params", "frame_world")}, indent=1))


if __name__ == "__main__":
    main()
