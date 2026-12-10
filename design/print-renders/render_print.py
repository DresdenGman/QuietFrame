"""Photoreal "as-printed" renders of every QuietFrame housing, in several filaments.

Blender 5.3, headless. From the repository root:

    blender --background --factory-startup --python design/print-renders/render_print.py -- \
        --refs DIR [--only NAME[,NAME...]] [--preview] [--out DIR]

The housings are the committed, printable STL files, imported unchanged (see `geometry_check` in the
manifest). Nose supports and the camera parts come from the v0.4 Blender file. `--refs DIR` points to the
reference parts that `design/v0.5-tof/build_tof_mount.py` writes but does not commit (the ToF board and
sensor envelopes); build them with:

    python design/v0.5-tof/build_tof_mount.py --out DIR/center
    python design/v0.5-tof/build_tof_mount.py --placement corner --out DIR/corner_gy530
    python design/v0.5-tof/build_tof_mount.py --placement corner --board pololu_3692 --out DIR/corner_pololu

The print look is procedural and physically scaled (1 unit = 1 mm): 0.20 mm layers on every wall (layers are
horizontal because the README prints the lower shell open side up and the cover flat), three perimeter loops and a
0.42 mm raster on upward faces, a fine build-plate texture underneath, layer-to-layer wobble, slow surface waviness
and a Z-seam. Relief finer than about two pixels fades to its average; the macros use true displacement. See
design/print-renders/README.md. These are renders of the published geometry, not photographs. Neither v0.4 nor v0.5 has been fabricated;
the grey filament matches the printed earlier prototype, and every colourway is a visualisation.
"""
import bpy, hashlib, json, math, os, sys, time
from pathlib import Path
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default=None, flag=False):
    if name not in ARGS:
        return default
    return True if flag else ARGS[ARGS.index(name) + 1]


PREVIEW = arg("--preview", False, True)
ONLY = set(filter(None, (arg("--only", "") or "").split(",")))
OUT = Path(arg("--out", str(ROOT / "assets" / "renders")))
REFS = Path(arg("--refs", str(ROOT / "build" / "tof_refs")))
SAMPLES = int(arg("--samples", 96 if PREVIEW else 512))
SCALE = float(arg("--scale", 0.4 if PREVIEW else 1.0))
BORDER = [float(v) for v in arg("--border", "").split(",")] if arg("--border") else None   # x0,y0,x1,y1 (0-1, y up)

LAYER = 0.20          # mm, layer height
LINE = 0.42           # mm, extrusion width (top-skin raster pitch)
Z0 = -24.96           # mm, lowest point of the lower shell (first layer starts here)

# --------------------------------------------------------------------------- filaments
def srgb(r, g, b):
    def lin(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b), 1.0)


# kind: pla (matte, slight subsurface), petg (glossier), silk (anisotropic, metallic sheen), clear (translucent PETG)
FILAMENTS = {
    "grey_pla":    dict(label="Grey PLA", kind="pla", rgb=srgb(90, 94, 99)),
    "black_pla":   dict(label="Matte black PLA", kind="pla", rgb=srgb(30, 31, 33)),
    "white_pla":   dict(label="White PLA", kind="pla", rgb=srgb(228, 226, 220), sss=0.35),
    "orange_pla":  dict(label="Signal orange PLA", kind="pla", rgb=srgb(222, 88, 26), sss=0.2),
    "sage_pla":    dict(label="Sage green PLA", kind="pla", rgb=srgb(132, 150, 118)),
    "navy_petg":   dict(label="Navy PETG", kind="petg", rgb=srgb(32, 48, 86)),
    "silk_silver": dict(label="Silk silver PLA", kind="silk", rgb=srgb(176, 179, 184)),
    "clear_petg":  dict(label="Translucent blue PETG", kind="clear", rgb=srgb(120, 175, 220)),
    "charcoal_pla": dict(label="Charcoal PLA", kind="pla", rgb=srgb(54, 57, 61)),
}
# colourway = (lower shell filament, cover filament)
COLOURWAYS = {
    "grey": ("grey_pla", "grey_pla"),
    "black": ("black_pla", "black_pla"),
    "white": ("white_pla", "white_pla"),
    "orange": ("orange_pla", "orange_pla"),
    "sage": ("sage_pla", "sage_pla"),
    "navy_petg": ("navy_petg", "navy_petg"),
    "silk_silver": ("silk_silver", "silk_silver"),
    "clear_petg": ("clear_petg", "clear_petg"),
    "two_tone": ("charcoal_pla", "orange_pla"),
}

# --------------------------------------------------------------------------- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 0.001
scene.unit_settings.length_unit = "MILLIMETERS"
scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    if arg("--cpu", False, True):
        raise RuntimeError("CPU requested")
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    scene.cycles.device = "GPU"
except Exception:
    scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.004
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.cycles.max_bounces = 16
scene.cycles.transmission_bounces = 16
scene.cycles.glossy_bounces = 8
scene.cycles.diffuse_bounces = 12
scene.cycles.transparent_max_bounces = 16
scene.cycles.blur_glossy = 0.5
scene.cycles.filter_width = 1.6
scene.cycles.seed = 7
scene.cycles.max_subdivisions = int(arg("--maxsub", 16))
scene.cycles.offscreen_dicing_scale = 32.0   # geometry outside the frame only casts shadows; keep it coarse
GPU_DEVICE = scene.cycles.device
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Base Contrast"
scene.view_settings.exposure = -1.35
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_depth = "8"
scene.render.image_settings.compression = 90

world = bpy.data.worlds.new("Studio ambience")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.62, 0.62, 0.62, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.12


def link(nt, a, b):
    nt.links.new(a, b)


def node(nt, kind, **inputs):
    n = nt.nodes.new(kind)
    for k, v in inputs.items():
        if k.startswith("_"):
            setattr(n, k[1:], v)
        else:
            n.inputs[k].default_value = v
    return n


def math_node(nt, op, a=None, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            link(nt, v, n.inputs[i])
    return n.outputs[0]


def smoothstep_node(nt, value, lo, hi):
    n = node(nt, "ShaderNodeMapRange", **{"From Min": lo, "From Max": hi})
    n.interpolation_type = "SMOOTHSTEP"
    link(nt, value, n.inputs["Value"])
    return n.outputs[0]


def attr(nt, name):
    n = node(nt, "ShaderNodeAttribute", _attribute_type="OBJECT", _attribute_name=name)
    return n.outputs["Fac"]


def profile(nt, frac):
    """Cross-section of one extruded line across its width, frac in [0, 1): flat crown, rounded flanks."""
    t = math_node(nt, "SUBTRACT", math_node(nt, "MULTIPLY", frac, 2.0), 1.0)
    t2 = math_node(nt, "MULTIPLY", t, t)
    return math_node(nt, "SUBTRACT", 1.0, math_node(nt, "MULTIPLY", t2, t2))


def periodic(nt, value, period):
    u = math_node(nt, "DIVIDE", value, period)
    idx = math_node(nt, "FLOOR", u)
    return idx, math_node(nt, "SUBTRACT", u, idx)


# Distance (mm) from every point of a part's upward faces to the edge of that face, as an image per part; drives
# the perimeter loops that a slicer lays around the top-skin raster. Filled in by build_top_field() per model.
FIELD_IMAGES = {k: bpy.data.images.new(f"qf top-face distance / {k}", 4, 4, float_buffer=True, alpha=False)
                for k in ("lower", "upper")}


def print_material(key, seam_xy, thin=False):
    """Principled filament material with a physically scaled FDM height field.

    Per-object custom properties (read with Attribute nodes): qf_z0 = Z of the part's first layer; qf_field = 1
    (lower shell) or 2 (cover) selects the top-face distance image, framed by qf_fx0, qf_fy0, qf_fw, qf_fh (mm).
    The Value node "qf_k" (mm per pixel per mm of distance) is set per shot: texture finer than about two pixels is
    faded to its average, as a lens and sensor would, instead of aliasing into a mottled pattern.
    """
    f = FILAMENTS[key]
    k = f["kind"]
    m = bpy.data.materials.new(f"Print / {f['label']}" + (" / thin part" if thin else ""))
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    out = nt.nodes["Material Output"]
    tc = node(nt, "ShaderNodeTexCoord")
    sep = node(nt, "ShaderNodeSeparateXYZ")
    link(nt, tc.outputs["Object"], sep.inputs[0])
    geo = node(nt, "ShaderNodeNewGeometry")
    nsep = node(nt, "ShaderNodeSeparateXYZ")
    link(nt, geo.outputs["Normal"], nsep.inputs[0])
    x, y, z, nz = sep.outputs[0], sep.outputs[1], sep.outputs[2], nsep.outputs[2]

    # ---- level of detail: pixels per layer / per line at this shading point
    kval = nt.nodes.new("ShaderNodeValue")
    kval.name = "qf_k"
    kval.outputs[0].default_value = 1e-3
    camd = node(nt, "ShaderNodeCameraData")
    foot = math_node(nt, "MULTIPLY", camd.outputs["View Distance"], kval.outputs[0])
    fade_w = smoothstep_node(nt, math_node(nt, "DIVIDE", LAYER, foot), 1.2, 2.6)
    fade_g = smoothstep_node(nt, math_node(nt, "DIVIDE", 0.33, foot), 1.4, 3.0)
    fade_s = smoothstep_node(nt, math_node(nt, "DIVIDE", LINE, foot), 1.6, 3.6)
    rval = nt.nodes.new("ShaderNodeValue")
    rval.name = "qf_relief"
    rval.outputs[0].default_value = 1.0
    relief = rval.outputs[0]

    # ---- walls: one bead per 0.20 mm layer, counted from the part's own first layer
    zrel = math_node(nt, "SUBTRACT", z, attr(nt, "qf_z0"))
    jit = node(nt, "ShaderNodeTexNoise", _noise_dimensions="1D", Scale=2.2, Detail=1.0)
    link(nt, zrel, jit.inputs["W"])
    zj = math_node(nt, "ADD", zrel, math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", jit.outputs["Fac"], 0.5), 0.035))
    idx, fr = periodic(nt, zj, LAYER)
    bead = profile(nt, fr)
    wn = node(nt, "ShaderNodeTexWhiteNoise", _noise_dimensions="1D")
    link(nt, idx, wn.inputs["W"])
    wobble = wn.outputs["Value"]
    # bead height varies along each line (flow, cooling)
    flow = node(nt, "ShaderNodeTexNoise", Scale=0.9, Detail=2.0, Roughness=0.55)
    link(nt, tc.outputs["Object"], flow.inputs["Vector"])
    bead = math_node(nt, "MULTIPLY", bead, math_node(nt, "ADD", 0.7, math_node(nt, "MULTIPLY", flow.outputs["Fac"], 0.6)))
    fine = math_node(nt, "ADD", math_node(nt, "MULTIPLY", bead, 0.022), math_node(nt, "MULTIPLY", wobble, 0.012))
    fine = math_node(nt, "MULTIPLY", fine, fade_w)
    # Z-seam: a vertical column of start/stop blobs at one point of the outer wall
    dx = math_node(nt, "SUBTRACT", x, seam_xy[0])
    dy = math_node(nt, "SUBTRACT", y, seam_xy[1])
    r2 = math_node(nt, "ADD", math_node(nt, "MULTIPLY", dx, dx), math_node(nt, "MULTIPLY", dy, dy))
    seam = math_node(nt, "EXPONENT", math_node(nt, "MULTIPLY", r2, -1.0 / (0.35 ** 2)))
    seam = math_node(nt, "MULTIPLY", seam, math_node(nt, "ADD", 0.6, math_node(nt, "MULTIPLY", wobble, 0.8)))
    # slow Z-banding (about 3 mm) and shell waviness (about 15 mm); resolved at every scale
    band = node(nt, "ShaderNodeTexNoise", _noise_dimensions="1D", Scale=0.35, Detail=3.0)
    link(nt, z, band.inputs["W"])
    wav = node(nt, "ShaderNodeTexNoise", Scale=0.07, Detail=2.0, Roughness=0.5)
    link(nt, tc.outputs["Object"], wav.inputs["Vector"])
    # layer-to-layer irregularity at the scale of a few layers (extrusion and Z-wobble): where single 0.20 mm layers
    # are below the pixel size, these resolvable groups are what a camera records as fine horizontal striation
    g1 = node(nt, "ShaderNodeTexNoise", _noise_dimensions="1D", Scale=1.2, Detail=1.0)
    link(nt, zrel, g1.inputs["W"])
    g2 = node(nt, "ShaderNodeTexNoise", _noise_dimensions="1D", Scale=3.0, Detail=1.0)
    link(nt, math_node(nt, "ADD", zrel, 17.0), g2.inputs["W"])
    g1c = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", g1.outputs["Fac"], 0.5), relief)
    g2c = math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", g2.outputs["Fac"], 0.5), fade_g), relief)
    groups = math_node(nt, "ADD", math_node(nt, "MULTIPLY", g1c, 0.02), math_node(nt, "MULTIPLY", g2c, 0.012))
    wall = math_node(nt, "ADD", fine, math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", band.outputs["Fac"], 0.025), relief))
    wall = math_node(nt, "ADD", wall, groups)
    wall = math_node(nt, "ADD", wall, math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", wav.outputs["Fac"], 0.012 if k == "clear" else 0.045), relief))
    wall = math_node(nt, "ADD", wall, math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", seam, 0.05), fade_w))

    # ---- top skin: three perimeter loops along the face edge, then a diagonal 0.42 mm raster
    _, rf = periodic(nt, math_node(nt, "ADD", x, y), LINE * math.sqrt(2))
    raster = profile(nt, rf)
    fsel = attr(nt, "qf_field")
    uvc = node(nt, "ShaderNodeCombineXYZ")
    link(nt, math_node(nt, "DIVIDE", math_node(nt, "SUBTRACT", x, attr(nt, "qf_fx0")), attr(nt, "qf_fw")), uvc.inputs[0])
    link(nt, math_node(nt, "DIVIDE", math_node(nt, "SUBTRACT", y, attr(nt, "qf_fy0")), attr(nt, "qf_fh")), uvc.inputs[1])
    dist = []
    for part in ("lower", "upper"):
        im = node(nt, "ShaderNodeTexImage", _interpolation="Linear", _extension="EXTEND")
        im.image = FIELD_IMAGES[part]
        link(nt, uvc.outputs[0], im.inputs["Vector"])
        dist.append(im.outputs["Color"])
    dmix = node(nt, "ShaderNodeMix", _data_type="FLOAT")
    link(nt, smoothstep_node(nt, fsel, 1.4, 1.6), dmix.inputs["Factor"])
    sepd0 = node(nt, "ShaderNodeSeparateColor")
    sepd1 = node(nt, "ShaderNodeSeparateColor")
    link(nt, dist[0], sepd0.inputs[0])
    link(nt, dist[1], sepd1.inputs[0])
    link(nt, sepd0.outputs[0], dmix.inputs["A"])
    link(nt, sepd1.outputs[0], dmix.inputs["B"])
    d = dmix.outputs["Result"]
    _, pf = periodic(nt, d, LINE)
    perim = profile(nt, pf)
    in_perim = math_node(nt, "SUBTRACT", 1.0, smoothstep_node(nt, d, 3 * LINE - 0.03, 3 * LINE + 0.03))
    in_perim = math_node(nt, "MULTIPLY", in_perim, smoothstep_node(nt, fsel, 0.4, 0.6))
    pm = node(nt, "ShaderNodeMix", _data_type="FLOAT")
    link(nt, in_perim, pm.inputs["Factor"])
    link(nt, raster, pm.inputs["A"])
    link(nt, perim, pm.inputs["B"])
    skin_prof = pm.outputs["Result"]
    skin = math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", skin_prof, 0.010), fade_s)
    top = smoothstep_node(nt, nz, 0.985, 0.997)
    # ---- underside: fine textured build-plate finish
    plate = node(nt, "ShaderNodeTexNoise", Scale=3.5, Detail=4.0, Roughness=0.6)
    link(nt, tc.outputs["Object"], plate.inputs["Vector"])
    bot = node(nt, "ShaderNodeMapRange", **{"From Min": -0.985, "From Max": -0.997})
    bot.interpolation_type = "SMOOTHSTEP"
    link(nt, nz, bot.inputs["Value"])
    h = node(nt, "ShaderNodeMix", _data_type="FLOAT")
    link(nt, top, h.inputs["Factor"])
    link(nt, wall, h.inputs["A"])
    link(nt, skin, h.inputs["B"])
    h2 = node(nt, "ShaderNodeMix", _data_type="FLOAT")
    link(nt, bot.outputs[0], h2.inputs["Factor"])
    link(nt, h.outputs["Result"], h2.inputs["A"])
    link(nt, math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", plate.outputs["Fac"], 0.02), fade_s), h2.inputs["B"])
    height = h2.outputs["Result"]
    bump = node(nt, "ShaderNodeBump", Strength=1.0, Distance=1.0)
    bump.name = "qf_bump"
    link(nt, height, bump.inputs["Height"])
    # True displacement carries only the zero-mean bead and line profiles: on either side of a sharp facet edge the
    # surface moves along different normals, and a small, centred offset keeps that seam under half a pixel. The
    # rest of the height field (banding, waviness, wobble, seam) stays a bump on top of the displaced surface.
    # walls: only the smooth fundamental of the bead profile is real geometry (the stair-step outline); the sharp
    # valley between beads stays in the bump, because sampling a cusp differently in neighbouring dicing patches
    # leaves dark dashes along the STL's facet edges
    fund = math_node(nt, "COSINE", math_node(nt, "MULTIPLY", fr, 2 * math.pi))
    dw = math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", fund, -0.0095), fade_w)
    fmix = node(nt, "ShaderNodeMix", _data_type="FLOAT")
    link(nt, in_perim, fmix.inputs["Factor"])
    link(nt, math_node(nt, "COSINE", math_node(nt, "MULTIPLY", rf, 2 * math.pi)), fmix.inputs["A"])
    link(nt, math_node(nt, "COSINE", math_node(nt, "MULTIPLY", pf, 2 * math.pi)), fmix.inputs["B"])
    ds = math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", fmix.outputs["Result"], -0.0043), fade_s)
    dmixn = node(nt, "ShaderNodeMix", _data_type="FLOAT")
    link(nt, top, dmixn.inputs["Factor"])
    link(nt, dw, dmixn.inputs["A"])
    link(nt, ds, dmixn.inputs["B"])
    dh = math_node(nt, "MULTIPLY", dmixn.outputs["Result"], math_node(nt, "SUBTRACT", 1.0, bot.outputs[0]))
    # Displace along the vertex-averaged normal stored in "qf_dn" (one direction per vertex, shared by the faces on
    # both sides of a sharp facet edge), not the split shading normal: the surface stays closed along every edge.
    dn = node(nt, "ShaderNodeAttribute", _attribute_type="GEOMETRY", _attribute_name="qf_dn")
    dvec = node(nt, "ShaderNodeVectorMath", _operation="SCALE")
    link(nt, dn.outputs["Vector"], dvec.inputs[0])
    link(nt, dh, dvec.inputs["Scale"])
    disp = node(nt, "ShaderNodeVectorDisplacement", Midlevel=0.0, Scale=1.0, _space="OBJECT")
    disp.name = "qf_disp"
    link(nt, dvec.outputs["Vector"], disp.inputs["Vector"])
    bump_rest = node(nt, "ShaderNodeBump", Strength=1.0, Distance=1.0)
    bump_rest.name = "qf_bump_rest"
    link(nt, math_node(nt, "SUBTRACT", height, dh), bump_rest.inputs["Height"])
    if not arg("--nobump", False, True):
        link(nt, bump.outputs["Normal"], bsdf.inputs["Normal"])

    # ---- colour: tiny per-layer tone variation, darker in the bead valleys
    tone = math_node(nt, "ADD", 1.0, math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", wobble, 0.5),
                                                 math_node(nt, "MULTIPLY", fade_w, 0.03)))
    valley = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", bead, 1.0), math_node(nt, "MULTIPLY", fade_w, 0.03))
    tone = math_node(nt, "MULTIPLY", tone, math_node(nt, "ADD", 1.0, valley))
    gtone = math_node(nt, "ADD", math_node(nt, "MULTIPLY", g1c, 0.07), math_node(nt, "MULTIPLY", g2c, 0.05))
    tone = math_node(nt, "MULTIPLY", tone, math_node(nt, "ADD", 1.0, math_node(nt, "MULTIPLY", gtone, math_node(nt, "SUBTRACT", 1.0, top))))
    col = node(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY", Factor=1.0)
    col.inputs["A"].default_value = f["rgb"]
    comb = node(nt, "ShaderNodeCombineColor")
    for i in range(3):
        link(nt, tone, comb.inputs[i])
    link(nt, comb.outputs[0], col.inputs["B"])
    link(nt, col.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["IOR"].default_value = 1.5
    rough = 0.38
    if k == "pla":
        bsdf.inputs["Subsurface Weight"].default_value = 0.0 if thin else f.get("sss", 0.0)
        bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.85, 0.7)
        bsdf.inputs["Subsurface Scale"].default_value = 0.6
        bsdf.inputs["Sheen Weight"].default_value = 0.15
        bsdf.inputs["Sheen Roughness"].default_value = 0.4
    elif k == "petg":
        rough = 0.13
        bsdf.inputs["IOR"].default_value = 1.57
    elif k == "silk":
        rough = 0.11
        bsdf.inputs["Metallic"].default_value = 0.8
        bsdf.inputs["Anisotropic"].default_value = 0.85
        tan = node(nt, "ShaderNodeTangent", _direction_type="RADIAL", _axis="Z")
        link(nt, tan.outputs["Tangent"], bsdf.inputs["Tangent"])
    elif k == "clear":
        rough = 0.2
        bsdf.inputs["Transmission Weight"].default_value = 1.0
        bsdf.inputs["IOR"].default_value = 1.57
        nt.links.remove(bsdf.inputs["Base Color"].links[0])
        bsdf.inputs["Base Color"].default_value = (0.92, 0.96, 1.0, 1)
        vol = node(nt, "ShaderNodeVolumeAbsorption", Density=0.2)
        vol.inputs["Color"].default_value = f["rgb"]
        link(nt, vol.outputs[0], out.inputs["Volume"])
    if k in ("pla", "petg"):
        # walls are finely grooved along the layers: highlights stretch across them, as on brushed metal
        aniso = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", 1.0, top), 0.55 if k == "pla" else 0.4)
        link(nt, aniso, bsdf.inputs["Anisotropic"])
        tan = node(nt, "ShaderNodeTangent", _direction_type="RADIAL", _axis="Z")
        link(nt, tan.outputs["Tangent"], bsdf.inputs["Tangent"])
    # the ironed-flat top skin is glossier than the walls; gloss also varies a little from layer group to group
    rvar = math_node(nt, "ADD", 1.0, math_node(nt, "MULTIPLY", g1c, 0.5))
    link(nt, math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", rough, rvar),
                       math_node(nt, "SUBTRACT", 1.0, math_node(nt, "MULTIPLY", top, 0.3))),
         bsdf.inputs["Roughness"])
    return m


def set_displacement(on):
    """True displacement (adaptive subdivision, about one micropolygon per pixel) for close-ups, so silhouettes and
    chamfers show the stair-stepping of the layers; bump mapping everywhere else."""
    for mats in (MATS, MATS_THIN):
        for m in mats.values():
            nt = m.node_tree
            bsdf = nt.nodes["Principled BSDF"]
            out = nt.nodes["Material Output"]
            for l in list(bsdf.inputs["Normal"].links) + list(out.inputs["Displacement"].links):
                nt.links.remove(l)
            if on:
                link(nt, nt.nodes["qf_disp"].outputs[0], out.inputs["Displacement"])
                link(nt, nt.nodes["qf_bump_rest"].outputs["Normal"], bsdf.inputs["Normal"])
                m.displacement_method = "BOTH"
            else:
                if not arg("--nobump", False, True):
                    link(nt, nt.nodes["qf_bump"].outputs["Normal"], bsdf.inputs["Normal"])
                m.displacement_method = "BUMP"
    for o in (state["lower"], state["upper"], state["nose"]):
        md = o.modifiers.get("qf adaptive") or o.modifiers.new("qf adaptive", "SUBSURF")
        md.subdivision_type = "SIMPLE"
        md.use_adaptive_subdivision = on
        md.adaptive_pixel_size = 2.0       # one 0.20 mm layer still spans about 14 px in the macros
        md.levels = 0
        md.render_levels = 0
        md.show_render = on


def set_lod(mm_per_px_per_mm):
    for mats in (MATS, MATS_THIN):
        for m in mats.values():
            m.node_tree.nodes["qf_k"].outputs[0].default_value = mm_per_px_per_mm


def set_print_look(relief=1.0, sss=1.0):
    """Per-shot scale of the slow shell relief (banding and waviness) and of PLA subsurface scattering."""
    for thin, mats in ((False, MATS), (True, MATS_THIN)):
        for key, m in mats.items():
            m.node_tree.nodes["qf_relief"].outputs[0].default_value = relief
            if FILAMENTS[key]["kind"] == "pla" and not thin:
                b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                b.inputs["Subsurface Weight"].default_value = FILAMENTS[key].get("sss", 0.0) * sss


def plain(name, rgb, rough=0.5, metal=0.0, **extra):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k, v in extra.items():
        b.inputs[k].default_value = v
    return m


M_BEZEL = plain("Camera ring / brushed aluminium", srgb(170, 172, 175), 0.28, 1.0, Anisotropic=0.5)
M_LENS = plain("Camera lens / coated glass", srgb(8, 10, 14), 0.04, 0.0, **{"Coat Weight": 1.0, "Coat Roughness": 0.02})
M_LENS_GLASS = plain("Camera cover glass", (1, 1, 1, 1), 0.02, 0.0, **{"Transmission Weight": 1.0, "IOR": 1.52})
M_SENSOR = plain("ToF sensor / black LGA", srgb(14, 14, 16), 0.32)
M_PCB_PURPLE = plain("PCB / purple solder mask", srgb(78, 40, 110), 0.3, **{"Coat Weight": 0.6, "Coat Roughness": 0.12})
M_PCB_BLUE = plain("PCB / blue solder mask", srgb(26, 66, 140), 0.3, **{"Coat Weight": 0.6, "Coat Roughness": 0.12})
M_EPOXY = plain("Component / black epoxy", srgb(22, 22, 24), 0.45)
M_CERAMIC = plain("Component / MLCC ceramic", srgb(168, 140, 100), 0.5)
M_TIN = plain("Component / tinned terminal", srgb(205, 205, 210), 0.25, 1.0)
M_GOLD = plain("PCB / ENIG pad", srgb(214, 178, 96), 0.22, 1.0)
M_SILK = plain("PCB / white silkscreen", srgb(225, 225, 220), 0.6)
M_APERTURE = plain("ToF sensor / aperture glass", srgb(10, 8, 14), 0.03, 0.0,
                   **{"Coat Weight": 1.0, "Coat Roughness": 0.01, "Coat Tint": srgb(150, 120, 170)})
for _m in (M_PCB_PURPLE, M_PCB_BLUE):     # solder mask over copper: faint orange-peel and gloss variation
    _nt = _m.node_tree
    _n = node(_nt, "ShaderNodeTexNoise", Scale=4.0, Detail=4.0, Roughness=0.6)
    _b = node(_nt, "ShaderNodeBump", Strength=0.15, Distance=0.02)
    link(_nt, _n.outputs["Fac"], _b.inputs["Height"])
    link(_nt, _b.outputs["Normal"], _nt.nodes["Principled BSDF"].inputs["Normal"])

# --------------------------------------------------------------------------- geometry
def import_stl(path, name):
    bpy.ops.wm.stl_import(filepath=str(path))
    o = bpy.context.selected_objects[0]
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = False
    # smooth only across the micro-bevels (faceted design: keep the facets crisp)
    o.data.set_sharp_from_angle(angle=math.radians(32))
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def v04_parts():
    """Nose supports and camera parts, appended from the v0.4 design file (unchanged)."""
    names = ["SOURCE / original nose supports", "Camera / concept front bezel", "Camera / curved optic",
             "Camera / front optical surface"]
    with bpy.data.libraries.load(str(ROOT / "design/v0.4/AI_Glasses_Continuous_Facets_v0.4.blend")) as (src, dst):
        dst.objects = [n for n in src.objects if n in names]
    objs = {}
    for o in dst.objects:
        scene.collection.objects.link(o)
        o.data = o.data.copy()
        o.data.materials.clear()
        objs[o.name] = o
    # The nose supports are stored as an unwelded triangle soup (every triangle has its own vertices), which
    # renders with black speckles. Weld coincident vertices (0.1 micron) and make normals consistent; the
    # shape is unchanged.
    import bmesh
    nose = objs["SOURCE / original nose supports"]
    bm = bmesh.new()
    bm.from_mesh(nose.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:        # make normals point outwards (matters for translucent filament)
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(nose.data)
    bm.free()
    nose.data.set_sharp_from_angle(angle=math.radians(40))
    objs["Camera / concept front bezel"].data.materials.append(M_BEZEL)
    objs["Camera / curved optic"].data.materials.append(M_LENS)
    objs["Camera / front optical surface"].data.materials.append(M_LENS_GLASS)
    return objs


MODELS = {
    "v04": dict(label="Continuous Facets v0.4", lower="design/v0.4/housing_lower.stl",
                upper="design/v0.4/housing_upper.stl"),
    "v05_center": dict(label="v0.5 ToF, centre window (GY-530)", lower="design/v0.5-tof/housing_lower_tof.stl",
                       upper="design/v0.5-tof/housing_upper_tof.stl", refs="center", pcb=M_PCB_PURPLE, pcb_t=1.0),
    "v05_corner_gy530": dict(label="v0.5 ToF, corner window (GY-530)",
                             lower="design/v0.5-tof/variant_gy530_corner/housing_lower_tof.stl",
                             upper="design/v0.4/housing_upper.stl", refs="corner_gy530", pcb=M_PCB_PURPLE, pcb_t=1.0),
    "v05_corner_pololu": dict(label="v0.5 ToF, corner window (Pololu 3692)",
                              lower="design/v0.5-tof/variant_pololu_3692/housing_lower_tof.stl",
                              upper="design/v0.4/housing_upper.stl", refs="corner_pololu", pcb=M_PCB_BLUE, pcb_t=1.02),
}

state = {}


def detail_tof_board(board, sensor, pcb_t):
    """Turn the board keep-out envelope (PCB plus component height, one slab) into a populated module of the same
    outline: the PCB keeps its back face and true thickness; generic SMD parts, header pads and a silkscreen frame
    sit in front of it, and the sensor becomes an LGA package with its two apertures. Outline, sensor position and
    total depth are the envelope's; part placement is generic (seeded), not a copy of a specific board layout."""
    import bmesh
    import random
    from mathutils.bvhtree import BVHTree
    vs = [board.matrix_world @ v.co for v in board.data.vertices]
    mx = sum(v.x for v in vs) / len(vs)
    my = sum(v.y for v in vs) / len(vs)
    sxx = sum((v.x - mx) ** 2 for v in vs)
    syy = sum((v.y - my) ** 2 for v in vs)
    sxy = sum((v.x - mx) * (v.y - my) for v in vs)
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy)            # long axis of the board in plan
    u = Vector((math.cos(ang), math.sin(ang), 0))
    n = Vector((-u.y, u.x, 0))
    if n.y > 0:
        n = -n                                             # n points out of the front face (towards -Y)
    if u.cross(n).z < 0:
        u = -u
    zax = Vector((0, 0, 1))
    front = max(v.dot(n) for v in vs)
    back = min(v.dot(n) for v in vs)
    total = front - back
    pcb_front = back + pcb_t
    # squash the envelope to the PCB itself
    inv = board.matrix_world.inverted()
    for v in board.data.vertices:
        w = board.matrix_world @ v.co
        d = w.dot(n)
        w = w + n * ((back + (d - back) * pcb_t / total) - d)
        v.co = inv @ w
    board.data.update()
    us = [v.dot(u) for v in vs]
    zs = [v.z for v in vs]
    svs = [sensor.matrix_world @ v.co for v in sensor.data.vertices]
    su = [v.dot(u) for v in svs]
    sz = [v.z for v in svs]
    s_lo, s_hi = (min(su), min(sz)), (max(su), max(sz))
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    bvh = BVHTree.FromObject(board, depsgraph)
    binv = board.matrix_world.inverted()

    def on_board(uu, zz, r):
        for du, dz in ((0, 0), (r, r), (-r, r), (r, -r), (-r, -r)):
            p = u * (uu + du) + zax * (zz + dz) + n * (front + 1.0)
            hit = bvh.ray_cast(binv @ p, binv.to_3x3() @ -n)
            if hit[0] is None:
                return False
        return True

    def world_at(uu, zz, h):
        return u * uu + zax * zz + n * (pcb_front + h)

    made = []

    def block(name, du, dz, h, mats, at, z_off=0.0, ends=None):
        """Box of footprint du (along u) x dz (vertical) and height h on the PCB; `ends` mm of tinned terminal at both
        ends of the longer footprint side."""
        along = u if du >= dz else zax
        ln, sh = max(du, dz), min(du, dz)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * ln, v.co.y * h, v.co.z * sh))
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(sh, h) * 0.08, segments=2, affect="EDGES")
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        if ends:                                           # tinned terminals at both ends along u
            for poly in me.polygons:
                if abs(poly.center.x) > ln / 2 - ends:
                    poly.material_index = 1
        o = bpy.data.objects.new(name, me)
        scene.collection.objects.link(o)
        rot = Matrix((along, -n, along.cross(-n))).transposed().to_4x4()
        o.matrix_world = Matrix.Translation(world_at(at[0], at[1], h / 2 + z_off)) @ rot
        for poly in me.polygons:
            poly.use_smooth = False
        made.append(o)
        return o

    def disc(name, r, h, mat, at, base):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=r, radius2=r, depth=h)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        o = bpy.data.objects.new(name, me)
        scene.collection.objects.link(o)
        rot = Matrix((u, n.cross(u), n)).transposed().to_4x4()      # cone axis (local Z) along n
        o.matrix_world = Matrix.Translation(u * at[0] + zax * at[1] + n * (base + h / 2)) @ rot
        made.append(o)
        return o

    # sensor: LGA body on the PCB, apertures on its front face
    for v in sensor.data.vertices:
        w = sensor.matrix_world @ v.co
        d = w.dot(n)
        if d < (front + pcb_front) / 2:
            w = w + n * (pcb_front - d)
        v.co = sensor.matrix_world.inverted() @ w
    sensor.data.update()
    cu, cz = (s_lo[0] + s_hi[0]) / 2, (s_lo[1] + s_hi[1]) / 2
    sw = s_hi[0] - s_lo[0]
    disc("ToF sensor / emitter window", 0.36, 0.04, M_APERTURE, (cu - sw * 0.22, cz), front - 0.02)
    disc("ToF sensor / receiver window", 0.46, 0.04, M_APERTURE, (cu + sw * 0.2, cz), front - 0.02)
    # silkscreen frame round the sensor
    m = 0.35
    for (a, b, du, dz) in (((cu, s_hi[1] + m), None, sw + 2 * m, 0.15), ((cu, s_lo[1] - m), None, sw + 2 * m, 0.15),
                           ((s_lo[0] - m, cz), None, 0.15, (s_hi[1] - s_lo[1]) + 2 * m),
                           ((s_hi[0] + m, cz), None, 0.15, (s_hi[1] - s_lo[1]) + 2 * m)):
        block("PCB / silkscreen", du, dz, 0.02, [M_SILK], a)
    # header pads along the bottom (pin) edge
    zb = min(zs) + 1.25
    nu = int((max(us) - min(us) - 1.0) // 2.54)
    u0 = (max(us) + min(us)) / 2 - (nu - 1) * 2.54 / 2
    pads = []
    for i in range(nu):
        uu = u0 + i * 2.54
        if on_board(uu, zb, 0.8) and not (s_lo[0] - 1 < uu < s_hi[0] + 1 and s_lo[1] - 1 < zb < s_hi[1] + 1):
            disc("PCB / header pad", 0.8, 0.04, M_GOLD, (uu, zb), pcb_front)
            disc("PCB / header hole", 0.5, 0.06, M_EPOXY, (uu, zb), pcb_front - 0.01)
            pads.append((uu, zb))
    # generic SMD parts in the free area (seeded, deterministic)
    rng = random.Random(530)
    kinds = [("SOT-23", 2.9, 1.3, 1.0, [M_EPOXY]), ("SOT-23", 2.9, 1.3, 1.0, [M_EPOXY]),
             ("0603 resistor", 1.6, 0.8, 0.45, [M_EPOXY, M_TIN]), ("0603 resistor", 1.6, 0.8, 0.45, [M_EPOXY, M_TIN]),
             ("0603 resistor", 1.6, 0.8, 0.45, [M_EPOXY, M_TIN]), ("0402 resistor", 1.0, 0.5, 0.35, [M_EPOXY, M_TIN]),
             ("0603 capacitor", 1.6, 0.8, 0.8, [M_CERAMIC, M_TIN]), ("0603 capacitor", 1.6, 0.8, 0.8, [M_CERAMIC, M_TIN]),
             ("0402 capacitor", 1.0, 0.5, 0.5, [M_CERAMIC, M_TIN]), ("0402 capacitor", 1.0, 0.5, 0.5, [M_CERAMIC, M_TIN])]
    placed = [((s_lo[0] - 0.6, s_lo[1] - 0.6), (s_hi[0] + 0.6, s_hi[1] + 0.6))]
    placed += [((pu - 1.1, pz - 1.1), (pu + 1.1, pz + 1.1)) for pu, pz in pads]
    for name, du, dz, h, mats in kinds:
        if rng.random() < 0.5:
            du, dz = dz, du
        for _ in range(400):
            uu = rng.uniform(min(us) + 0.5 + du / 2, max(us) - 0.5 - du / 2)
            zz = rng.uniform(min(zs) + 0.5 + dz / 2, max(zs) - 0.5 - dz / 2)
            lo, hi = (uu - du / 2 - 0.35, zz - dz / 2 - 0.35), (uu + du / 2 + 0.35, zz + dz / 2 + 0.35)
            if any(lo[0] < b_hi[0] and hi[0] > b_lo[0] and lo[1] < b_hi[1] and hi[1] > b_lo[1] for b_lo, b_hi in placed):
                continue
            if not on_board(uu, zz, max(du, dz) / 2 + 0.3):
                continue
            block(f"Component / {name}", du, dz, h, mats, (uu, zz),
                  ends=None if name == "SOT-23" else 0.3 * min(du, dz) / 0.8)
            placed.append((lo, hi))
            if name == "SOT-23":                    # three gull-wing leads
                for lu, side in ((-0.95, -1), (0.95, -1), (0.0, 1)):
                    block("Component / lead", 0.4, 0.5, 0.15, [M_TIN],
                          (uu + (lu if du > dz else side * (dz / 2 + 0.2)),
                           zz + (side * (dz / 2 + 0.2) if du > dz else lu)))
            break
    return made


def load_model(key):
    for o in list(scene.objects):
        if o.get("qf_model"):
            bpy.data.objects.remove(o, do_unlink=True)
    spec = MODELS[key]
    lower = import_stl(ROOT / spec["lower"], "Lower shell")
    upper = import_stl(ROOT / spec["upper"], "Cover")
    parts = v04_parts()
    objs = [lower, upper, *parts.values()]
    if "refs" in spec:
        d = REFS / spec["refs"]
        b = import_stl(d / "ref_tof_board_envelope.stl", "ToF carrier board (envelope)")
        s = import_stl(d / "ref_tof_sensor.stl", "ToF sensor (envelope)")
        b.data.materials.append(spec["pcb"])
        s.data.materials.append(M_SENSOR)
        objs += [b, s] + detail_tof_board(b, s, spec["pcb_t"])
    for o in objs:
        o["qf_model"] = key
    nose = parts["SOURCE / original nose supports"]
    # each part's layers count from its own first layer: lower shell open side up, cover flat, supports flat
    for o in (lower, upper, nose):
        o["qf_z0"] = min(v.co.z for v in o.data.vertices)
        a = o.data.attributes.get("qf_dn") or o.data.attributes.new("qf_dn", "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", [c for vn in o.data.vertex_normals for c in vn.vector])
    build_top_field(lower, "lower", 1)
    build_top_field(upper, "upper", 2)
    camera_parts = [o for n, o in parts.items() if n.startswith("Camera /")]
    state.update(key=key, lower=lower, upper=upper, nose=nose, camera=camera_parts, objs=objs)
    return spec


def build_top_field(obj, part, sel, res=0.05, cap=2.0):
    """Rasterise the part's upward faces (normal z > 0.985) in plan at `res` mm and store, per pixel, the distance in
    mm to the edge of the face (capped), as FIELD_IMAGES[part]. Pure NumPy: Blender ships no SciPy."""
    import numpy as np
    me = obj.data
    me.calc_loop_triangles()
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    tri = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", tri)
    tri = tri.reshape(-1, 3)
    p0, p1, p2 = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
    n = np.cross(p1 - p0, p2 - p0)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    tops = np.where(n[:, 2] > 0.985)[0]
    x0, y0 = co[:, 0].min() - 1, co[:, 1].min() - 1
    W = int((co[:, 0].max() + 1 - x0) / res) + 1
    H = int((co[:, 1].max() + 1 - y0) / res) + 1
    mask = np.zeros((H, W), bool)
    for i in tops:
        a, b, c = (p0[i, :2] - (x0, y0)) / res, (p1[i, :2] - (x0, y0)) / res, (p2[i, :2] - (x0, y0)) / res
        lo = np.floor(np.minimum(np.minimum(a, b), c)).astype(int)
        hi = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1
        gx, gy = np.meshgrid(np.arange(lo[0], hi[0]) + 0.5, np.arange(lo[1], hi[1]) + 0.5)
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12:
            continue
        l1 = ((b[1] - c[1]) * (gx - c[0]) + (c[0] - b[0]) * (gy - c[1])) / den
        l2 = ((c[1] - a[1]) * (gx - c[0]) + (a[0] - c[0]) * (gy - c[1])) / den
        inside = (l1 >= -1e-6) & (l2 >= -1e-6) & (1 - l1 - l2 >= -1e-6)
        sub = mask[lo[1]:hi[1], lo[0]:hi[0]]
        sub |= inside[:sub.shape[0], :sub.shape[1]]
    # capped Euclidean distance to the nearest non-face pixel: exact 1-D row distance, then min over row offsets
    R = int(cap / res) + 1
    big = np.float32(R + 1)
    g = np.where(mask, big, 0).astype(np.float32)
    for s in range(1, R + 1):
        g[:, s:] = np.minimum(g[:, s:], np.where(mask[:, :-s], g[:, s:], s))
        g[:, :-s] = np.minimum(g[:, :-s], np.where(mask[:, s:], g[:, :-s], s))
    d2 = g * g
    for s in range(1, R + 1):
        d2[s:] = np.minimum(d2[s:], g[:-s] ** 2 + s * s)
        d2[:-s] = np.minimum(d2[:-s], g[s:] ** 2 + s * s)
    d = np.minimum(np.sqrt(d2) * res, cap).astype(np.float32)
    img = FIELD_IMAGES[part]
    img.scale(W, H)
    px = np.zeros((H, W, 4), np.float32)
    px[..., 0] = d
    px[..., 3] = 1
    img.pixels.foreach_set(px.ravel())
    img.update()
    obj["qf_field"] = sel
    obj["qf_fx0"], obj["qf_fy0"], obj["qf_fw"], obj["qf_fh"] = float(x0), float(y0), W * res, H * res
    print(f"top field {part}: {len(tops)} faces, {W}x{H} px, {mask.mean() * 100:.1f}% top", flush=True)


def apply_colourway(cw):
    lo, up = COLOURWAYS[cw]
    for o, fk, lib in ((state["lower"], lo, MATS), (state["upper"], up, MATS), (state["nose"], lo, MATS_THIN)):
        o.data.materials.clear()
        o.data.materials.append(lib[fk])


SEAM_XY = (73.0, 104.0)   # outside face of the right temple, near its rear end
MATS = {k: print_material(k, SEAM_XY) for k in FILAMENTS}
MATS_THIN = {k: print_material(k, SEAM_XY, thin=True) for k in FILAMENTS}

# --------------------------------------------------------------------------- studio
def sweep_material():
    m = plain("Studio sweep / matte paper", srgb(200, 197, 191), 0.85)
    nt = m.node_tree
    n = node(nt, "ShaderNodeTexNoise", Scale=0.004, Detail=1.0)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.52, 0.51, 0.49, 1)
    ramp.color_ramp.elements[1].color = (0.56, 0.55, 0.53, 1)
    link(nt, n.outputs["Fac"], ramp.inputs[0])
    link(nt, ramp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


M_SWEEP = sweep_material()


def build_sweep(az_deg):
    """Seamless paper sweep, curving up behind the product as seen from azimuth az_deg."""
    old = bpy.data.objects.get("Studio sweep")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    import bmesh
    bm = bmesh.new()
    prof = []
    for u in range(-3000, 260, 40):
        prof.append((u, 0.0))
    R = 420.0
    for i in range(1, 25):
        a = math.radians(90 * i / 24)
        prof.append((260 + R * math.sin(a), R * (1 - math.cos(a))))
    for zz in range(int(R) + 100, 3200, 200):
        prof.append((260 + R, zz))
    W = 6000
    rows = []
    for u, zz in prof:
        rows.append([bm.verts.new((w, u, zz)) for w in (-W / 2, W / 2)])
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    me = bpy.data.meshes.new("Studio sweep")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Studio sweep", me)
    scene.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(M_SWEEP)
    o.location = (0, 20, Z0 - 0.02)
    # local +Y points away from the camera
    o.rotation_euler = (0, 0, math.radians(az_deg))
    return o


def area(name, size, power, loc, target, shape="RECTANGLE", size_y=None, spread=180):
    l = bpy.data.lights.get(name) or bpy.data.lights.new(name, "AREA")
    l.shape = shape
    l.size = size
    l.size_y = size_y or size
    l.energy = power
    l.spread = math.radians(spread)
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, l)
    if o.name not in scene.collection.objects:
        scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def light_rig(az_deg, target, cam_loc):
    """Classic product rig placed relative to the camera direction: key, fill, rim, top, and a soft on-axis fill
    from behind the camera so that pockets and bores keep some detail, as a photographer's bounce card would."""
    t = Vector(target)

    def at(rel_az, el, dist):
        a = math.radians(az_deg + rel_az)
        e = math.radians(el)
        # azimuth 0 = camera in front (-Y), positive = camera moves to the viewer's right
        return t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist

    area("Key softbox", 380, 2.6e7, at(-55, 42, 900), t, size_y=380)
    area("Fill scrim", 900, 0.28e7, at(70, 18, 1100), t, size_y=600)
    area("Rim strip", 140, 1.1e7, at(160, 30, 800), t, size_y=900)
    area("Top diffuser", 900, 1.1e7, t + Vector((0, 0, 1100)), t)
    area("On-axis fill", 600, ON_AXIS_FILL, t + (Vector(cam_loc) - t).normalized() * 1200, t)


ON_AXIS_FILL = 0.55e7


# --------------------------------------------------------------------------- staged sets (generic props, modelled here)
def mat(name, rgb, rough=0.5, metal=0.0, bump=None, **extra):
    """Plain material, optionally with a fine noise bump (scale per mm, strength, distance in mm)."""
    m = plain(name, rgb, rough, metal, **extra)
    if bump:
        nt = m.node_tree
        n = node(nt, "ShaderNodeTexNoise", Scale=bump[0], Detail=6.0, Roughness=0.6)
        tc = node(nt, "ShaderNodeTexCoord")
        link(nt, tc.outputs["Object"], n.inputs["Vector"])
        b = node(nt, "ShaderNodeBump", Strength=bump[1], Distance=bump[2])
        link(nt, n.outputs["Fac"], b.inputs["Height"])
        link(nt, b.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    return m


def oak_material():
    """Oiled oak bench top: 140 mm planks along X, each with its own tone; growth rings with soft earlywood and darker
    latewood, long irregular grain streaks, fine seams between planks, satin oil finish."""
    m = plain("Table / oiled oak", srgb(170, 124, 80), 0.45, **{"Coat Weight": 0.08, "Coat Roughness": 0.3})
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord")
    sep = node(nt, "ShaderNodeSeparateXYZ")
    link(nt, tc.outputs["Object"], sep.inputs[0])
    x, y = sep.outputs[0], sep.outputs[1]
    plank, pf = periodic(nt, y, 140.0)
    rnd = node(nt, "ShaderNodeTexWhiteNoise", _noise_dimensions="1D")
    link(nt, plank, rnd.inputs["W"])
    rv = rnd.outputs["Value"]
    # per-plank offset so that neighbouring planks do not continue each other's figure
    off = math_node(nt, "MULTIPLY", rv, 900.0)
    gx = math_node(nt, "ADD", x, off)
    gy = math_node(nt, "ADD", y, math_node(nt, "MULTIPLY", rv, 37.0))
    v = node(nt, "ShaderNodeCombineXYZ")
    link(nt, math_node(nt, "MULTIPLY", gx, 0.0025), v.inputs[0])
    link(nt, math_node(nt, "MULTIPLY", gy, 0.02), v.inputs[1])
    link(nt, rv, v.inputs[2])
    # growth rings: the ring coordinate wanders with low-frequency noise, so rings bend, merge and change width
    wander = node(nt, "ShaderNodeTexNoise", Scale=1.0, Detail=3.0, Roughness=0.5)
    link(nt, v.outputs[0], wander.inputs["Vector"])
    # rift-sawn figure: rings about 3.5 mm apart, nearly straight along the board, drifting slowly across it
    rc = math_node(nt, "ADD", math_node(nt, "DIVIDE", gy, 3.5), math_node(nt, "MULTIPLY", wander.outputs["Fac"], 12.0))
    _, rfrac = periodic(nt, rc, 1.0)
    ring = smoothstep_node(nt, rfrac, 0.5, 0.97)        # latewood: the dark end of each ring
    # ring contrast changes along and across the board (growth varies year to year)
    rsv = node(nt, "ShaderNodeCombineXYZ")
    link(nt, math_node(nt, "MULTIPLY", gx, 0.008), rsv.inputs[0])
    link(nt, math_node(nt, "MULTIPLY", gy, 0.22), rsv.inputs[1])
    rstr = node(nt, "ShaderNodeTexNoise", Scale=1.0, Detail=2.0)
    link(nt, rsv.outputs[0], rstr.inputs["Vector"])
    ring = math_node(nt, "MULTIPLY", ring, math_node(nt, "ADD", 0.25, math_node(nt, "MULTIPLY", rstr.outputs["Fac"], 1.3)))
    sv = node(nt, "ShaderNodeCombineXYZ")
    link(nt, math_node(nt, "MULTIPLY", gx, 0.006), sv.inputs[0])
    link(nt, math_node(nt, "MULTIPLY", gy, 0.25), sv.inputs[1])
    streak = node(nt, "ShaderNodeTexNoise", Scale=1.0, Detail=6.0, Roughness=0.62)
    link(nt, sv.outputs[0], streak.inputs["Vector"])
    figure = node(nt, "ShaderNodeTexNoise", Scale=0.004, Detail=2.0)
    link(nt, tc.outputs["Object"], figure.inputs["Vector"])
    shade = math_node(nt, "ADD", math_node(nt, "MULTIPLY", ring, 0.5), math_node(nt, "MULTIPLY", streak.outputs["Fac"], 0.3))
    shade = math_node(nt, "ADD", shade, math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", rv, 0.5), 0.5))
    shade = math_node(nt, "ADD", shade, math_node(nt, "MULTIPLY", figure.outputs["Fac"], 0.45))
    # open pores of ring-porous oak: short dark dashes along the grain, densest in the earlywood
    pv = node(nt, "ShaderNodeCombineXYZ")
    link(nt, math_node(nt, "MULTIPLY", gx, 0.09), pv.inputs[0])
    link(nt, math_node(nt, "MULTIPLY", gy, 2.6), pv.inputs[1])
    pn = node(nt, "ShaderNodeTexNoise", Scale=1.0, Detail=1.0)
    link(nt, pv.outputs[0], pn.inputs["Vector"])
    pores = smoothstep_node(nt, pn.outputs["Fac"], 0.66, 0.74)
    pores = math_node(nt, "MULTIPLY", pores, math_node(nt, "SUBTRACT", 1.15, ring))
    # fine grain lines (a few per millimetre across the board, long along it)
    fv = node(nt, "ShaderNodeCombineXYZ")
    link(nt, math_node(nt, "MULTIPLY", gx, 0.012), fv.inputs[0])
    link(nt, math_node(nt, "MULTIPLY", gy, 1.1), fv.inputs[1])
    fl = node(nt, "ShaderNodeTexNoise", Scale=1.0, Detail=5.0, Roughness=0.65)
    link(nt, fv.outputs[0], fl.inputs["Vector"])
    # medullary ray flecks: small, lighter, satin lenses across the grain
    rv3 = node(nt, "ShaderNodeCombineXYZ")
    link(nt, math_node(nt, "MULTIPLY", gx, 0.35), rv3.inputs[0])
    link(nt, math_node(nt, "MULTIPLY", gy, 0.8), rv3.inputs[1])
    rays = node(nt, "ShaderNodeTexVoronoi", Scale=1.0, _feature="F1")
    link(nt, rv3.outputs[0], rays.inputs["Vector"])
    fleck = math_node(nt, "SUBTRACT", 1.0, smoothstep_node(nt, rays.outputs["Distance"], 0.04, 0.12))
    shade = math_node(nt, "ADD", shade, math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", fl.outputs["Fac"], 0.5), 0.5))
    shade = math_node(nt, "ADD", shade, math_node(nt, "MULTIPLY", pores, 0.55))
    shade = math_node(nt, "SUBTRACT", shade, math_node(nt, "MULTIPLY", fleck, 0.12))
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    lo, hi = ramp.color_ramp.elements
    lo.position, lo.color = 0.15, srgb(192, 144, 94)
    hi.position, hi.color = 0.95, srgb(118, 76, 42)
    ramp.color_ramp.elements.new(0.55).color = srgb(164, 112, 66)
    link(nt, shade, ramp.inputs[0])
    seam = math_node(nt, "MULTIPLY", smoothstep_node(nt, pf, 0.0, 0.004), math_node(nt, "SUBTRACT", 1.0, smoothstep_node(nt, pf, 0.996, 1.0)))
    col = node(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY", Factor=1.0)
    link(nt, ramp.outputs[0], col.inputs["A"])
    sc = node(nt, "ShaderNodeCombineColor")
    sv2 = math_node(nt, "ADD", 0.45, math_node(nt, "MULTIPLY", seam, 0.55))
    for i in range(3):
        link(nt, sv2, sc.inputs[i])
    link(nt, sc.outputs[0], col.inputs["B"])
    link(nt, col.outputs["Result"], bsdf.inputs["Base Color"])
    hgt = math_node(nt, "ADD", math_node(nt, "MULTIPLY", streak.outputs["Fac"], 0.02), math_node(nt, "MULTIPLY", seam, 0.15))
    hgt = math_node(nt, "SUBTRACT", hgt, math_node(nt, "MULTIPLY", pores, 0.006))
    # pores and grain lines hold less oil: a little less glossy there
    link(nt, math_node(nt, "ADD", 0.44, math_node(nt, "ADD", math_node(nt, "MULTIPLY", pores, 0.2),
                                                 math_node(nt, "MULTIPLY", fl.outputs["Fac"], 0.12))),
         bsdf.inputs["Roughness"])
    bump = node(nt, "ShaderNodeBump", Strength=1.0, Distance=1.0)
    link(nt, hgt, bump.inputs["Height"])
    link(nt, bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


M_OAK = oak_material()
M_PHONE_BODY = mat("Phone / graphite aluminium", srgb(58, 60, 64), 0.32, 1.0)
M_PHONE_GLASS = mat("Phone / black glass", srgb(6, 7, 9), 0.03, 0.0, **{"Coat Weight": 1.0, "Coat Roughness": 0.02})
M_CLOTH = mat("Notebook / bookcloth", srgb(54, 74, 66), 0.85, 0.0, bump=(1.6, 0.35, 0.3))
M_PAGES = mat("Notebook / paper block", srgb(236, 230, 214), 0.9, 0.0, bump=(0.5, 0.2, 0.2))
M_ELASTIC = mat("Notebook / elastic", srgb(26, 26, 28), 0.7, 0.0, bump=(3.0, 0.3, 0.2))
M_GLAZE = mat("Mug / glazed stoneware", srgb(224, 220, 210), 0.22, 0.0, bump=(0.05, 0.08, 1.0),
              **{"Coat Weight": 0.6, "Coat Roughness": 0.05})
M_COFFEE = mat("Mug / coffee", srgb(38, 22, 12), 0.04, 0.0)
def pei_material():
    """Powder-coated textured PEI on spring steel: gold, with a fine sparkling grain and soft mottling."""
    m = plain("Build sheet / textured PEI", srgb(184, 136, 62), 0.42, 0.55)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord")
    grain = node(nt, "ShaderNodeTexVoronoi", Scale=5.0, Randomness=1.0)
    link(nt, tc.outputs["Object"], grain.inputs["Vector"])
    mott = node(nt, "ShaderNodeTexNoise", Scale=0.05, Detail=3.0)
    link(nt, tc.outputs["Object"], mott.inputs["Vector"])
    wn = node(nt, "ShaderNodeTexWhiteNoise")
    link(nt, grain.outputs["Position"], wn.inputs["Vector"])
    tone = math_node(nt, "ADD", 0.86, math_node(nt, "ADD", math_node(nt, "MULTIPLY", wn.outputs["Value"], 0.2),
                                                  math_node(nt, "MULTIPLY", mott.outputs["Fac"], 0.12)))
    col = node(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY", Factor=1.0)
    col.inputs["A"].default_value = srgb(184, 136, 62)
    cc = node(nt, "ShaderNodeCombineColor")
    for i in range(3):
        link(nt, tone, cc.inputs[i])
    link(nt, cc.outputs[0], col.inputs["B"])
    link(nt, col.outputs["Result"], bsdf.inputs["Base Color"])
    link(nt, math_node(nt, "ADD", 0.3, math_node(nt, "MULTIPLY", wn.outputs["Value"], 0.25)), bsdf.inputs["Roughness"])
    hump = math_node(nt, "SUBTRACT", 1.0, smoothstep_node(nt, grain.outputs["Distance"], 0.0, 0.45))
    b = node(nt, "ShaderNodeBump", Strength=1.0, Distance=1.0)
    link(nt, math_node(nt, "MULTIPLY", hump, 0.03), b.inputs["Height"])
    link(nt, b.outputs["Normal"], bsdf.inputs["Normal"])
    return m


M_PEI = pei_material()
M_CARD = mat("Spool / cardboard", srgb(152, 116, 76), 0.85, 0.0, bump=(0.8, 0.2, 0.3))


def filament_material(rgb):
    """Wound 1.75 mm filament: rows along the spool axis, glossy strands."""
    m = plain("Spool / wound filament", rgb, 0.3)
    nt = m.node_tree
    tc = node(nt, "ShaderNodeTexCoord")
    sep = node(nt, "ShaderNodeSeparateXYZ")
    link(nt, tc.outputs["Object"], sep.inputs[0])
    _, f = periodic(nt, sep.outputs[2], 1.75)
    b = node(nt, "ShaderNodeBump", Strength=1.0, Distance=1.0)
    link(nt, math_node(nt, "MULTIPLY", profile(nt, f), 0.25), b.inputs["Height"])
    link(nt, b.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    return m


M_FILAMENT = filament_material(srgb(100, 104, 108))


def prop(name, bm, mats, loc, rot_deg=0.0, smooth_angle=35):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    for poly in me.polygons:
        poly.use_smooth = True
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(rot_deg))
    o["qf_set"] = True
    return o


def rounded_slab(sx, sy, sz, r, edge, segs=10):
    """Box with rounded vertical corners (radius r) and softened top/bottom edges (edge)."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz + sz / 2))
    vert_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-6]
    bmesh.ops.bevel(bm, geom=vert_edges, offset=r, segments=segs, affect="EDGES", profile=0.5, clamp_overlap=True)
    if edge > 0:
        flat = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
        bmesh.ops.bevel(bm, geom=flat, offset=edge, segments=3, affect="EDGES", profile=0.5, clamp_overlap=True)
    return bm


def lathe(points, segs=96):
    """Surface of revolution about Z from (radius, z) points."""
    import bmesh
    bm = bmesh.new()
    prev = None
    first = None
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ring = [bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in points]
        if prev:
            for j in range(len(points) - 1):
                bm.faces.new((prev[j], prev[j + 1], ring[j + 1], ring[j]))
        else:
            first = ring
        prev = ring
    for j in range(len(points) - 1):
        bm.faces.new((prev[j], prev[j + 1], first[j + 1], first[j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def mug_handle():
    """D-shaped handle swept along the radial plane (+X): an oval section (10 x 7 mm) on a path that leaves the wall
    at z = 80, bulges 30 mm out and returns at z = 24; both ends stop inside the 3.6 mm wall."""
    import bmesh
    bm = bmesh.new()
    path = []
    n = 40
    for i in range(n + 1):
        t = math.pi * i / n                       # 0 .. pi, top to bottom
        r = 39.2 + 31.0 * math.sin(t) ** 0.8
        z = 52 + 28 * math.cos(t) - 6 * math.sin(t) ** 2
        path.append(Vector((r, 0.0, z)))
    rings = []
    for i, p in enumerate(path):
        tng = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
        side = Vector((0, 1, 0))
        up = tng.cross(side).normalized()
        ring = []
        for j in range(20):
            a = 2 * math.pi * j / 20
            ring.append(bm.verts.new(p + side * (5.0 * math.cos(a)) + up * (3.5 * math.sin(a))))
        rings.append(ring)
    for a_, b_ in zip(rings, rings[1:]):
        for j in range(20):
            bm.faces.new((a_[j], a_[(j + 1) % 20], b_[(j + 1) % 20], b_[j]))
    for ring in (rings[0], rings[-1]):
        bm.faces.new(ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def table_top(z_top):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 3000, v.co.y * 2200, v.co.z * 40 + z_top - 20))
    o = prop("Bench / oak top", bm, [M_OAK], (0, 0, 0), smooth_angle=10)
    return o


def desk_set():
    table_top(Z0)
    # phone, screen up: aluminium band, black glass front
    import bmesh
    bm = rounded_slab(71.5, 147.0, 7.8, 9.0, 1.6)
    top = max(bm.faces, key=lambda f: f.calc_center_median().z * (f.normal.z > 0.99))
    res = bmesh.ops.inset_region(bm, faces=[top], thickness=1.3, depth=-0.05)
    top.material_index = 1
    prop("Phone", bm, [M_PHONE_BODY, M_PHONE_GLASS], (-232, -18, Z0), 18)
    # closed A5 notebook: two cloth boards, page block, cloth spine, elastic band
    nb = (168, 146, Z0)
    boards = [rounded_slab(150, 212, 2.2, 4.0, 0.5) for _ in range(2)]
    prop("Notebook / back board", boards[0], [M_CLOTH], nb, -14)
    o = prop("Notebook / front board", boards[1], [M_CLOTH], nb, -14)
    o.location.z += 2.2 + 11.0
    o = prop("Notebook / pages", rounded_slab(144, 206, 11.0, 3.0, 0.2), [M_PAGES], nb, -14)
    o.location.z += 2.2
    sp = rounded_slab(5.0, 212, 15.4, 1.0, 1.2)
    o = prop("Notebook / spine", sp, [M_CLOTH], nb, -14)
    a = math.radians(-14)
    o.location = (nb[0] - 73.5 * math.cos(a), nb[1] - 73.5 * math.sin(a), Z0)
    el = rounded_slab(7.0, 213, 0.9, 0.3, 0.2, segs=2)
    o = prop("Notebook / elastic", el, [M_ELASTIC], nb, -14)
    o.location = (nb[0] + 56 * math.cos(a), nb[1] + 56 * math.sin(a), Z0 + 15.4)
    # mug: glazed stoneware with a handle and coffee
    mug = lathe([(0, 0), (34, 0), (38.5, 1.2), (40.5, 4), (41, 9), (41, 90), (40.6, 93.5), (39.3, 95), (38, 94.6),
                 (37.4, 92.5), (37.4, 10), (35, 7.5), (0, 7.4)])
    o = prop("Mug", mug, [M_GLAZE], (200, -58, Z0), 0)
    coffee = lathe([(0, 0), (37.35, 0)], segs=96)
    prop("Mug / coffee", coffee, [M_COFFEE], (200, -58, Z0 + 76), 0)
    prop("Mug / handle", mug_handle(), [M_GLAZE], (200, -58, Z0), -30)


def maker_set():
    table_top(Z0 - 0.6)
    # textured PEI spring-steel sheet under the part
    prop("Build sheet", rounded_slab(235, 235, 0.6, 7.0, 0.2), [M_PEI], (0, 18, Z0 - 0.6), -6)
    # cardboard spool lying flat: two flanges, hub, wound filament
    sx, sy = 214, 52
    flange = [(29, 0), (100, 0), (100.6, 0.6), (100.6, 2.4), (100, 3), (29, 3), (28.4, 1.5), (29, 0)]
    prop("Spool / lower flange", lathe(flange, 128), [M_CARD], (sx, sy, Z0 - 0.6), 0)
    prop("Spool / upper flange", lathe(flange, 128), [M_CARD], (sx, sy, Z0 - 0.6 + 67), 0)
    prop("Spool / hub", lathe([(28.4, 3), (29.4, 3), (29.4, 67), (28.4, 67)], 96), [M_CARD], (sx, sy, Z0 - 0.6), 0)
    wound = lathe([(30, 3), (88, 3), (89.2, 4.5), (89.6, 35), (89.2, 65.5), (88, 67), (30, 67)], 128)
    prop("Spool / filament", wound, [M_FILAMENT], (sx, sy, Z0 - 0.6), 0)
    # a printed 20 mm test cube, same print model as the housing
    cube = rounded_slab(25, 25, 25, 0.4, 0.3, segs=3)
    o = prop("Printed test cube", cube, [MATS["orange_pla"]], (-158, -74, Z0 - 0.6 + 0.6), 24)
    o["qf_z0"] = 0.0


# --------------------------------------------------------------------------- promotional sets (generic props, modelled here)
def stretched_noise(nt, sx, sy, detail=4.0):
    tc = node(nt, "ShaderNodeTexCoord")
    mp = node(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (sx, sy, 1.0)
    link(nt, tc.outputs["Object"], mp.inputs["Vector"])
    n = node(nt, "ShaderNodeTexNoise", Scale=1.0, Detail=detail, Roughness=0.6)
    link(nt, mp.outputs["Vector"], n.inputs["Vector"])
    return n.outputs["Fac"]


def linen_material(rgb):
    """Plain-weave linen: slubby threads in both directions, soft sheen."""
    m = plain("Bedside / linen", rgb, 0.9, **{"Sheen Weight": 0.5, "Sheen Roughness": 0.5})
    nt = m.node_tree
    warp = stretched_noise(nt, 0.02, 1.4)
    weft = stretched_noise(nt, 1.4, 0.02)
    h = math_node(nt, "ADD", warp, weft)
    b = node(nt, "ShaderNodeBump", Strength=0.6, Distance=0.25)
    link(nt, h, b.inputs["Height"])
    link(nt, b.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    col = node(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY", Factor=1.0)
    col.inputs["A"].default_value = rgb
    cc = node(nt, "ShaderNodeCombineColor")
    tone = math_node(nt, "ADD", 0.8, math_node(nt, "MULTIPLY", h, 0.2))
    for i in range(3):
        link(nt, tone, cc.inputs[i])
    link(nt, cc.outputs[0], col.inputs["B"])
    link(nt, col.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def travertine_material():
    """Honed travertine: cream stone in soft bedding bands along X, with small open pores."""
    m = plain("Art / honed travertine", srgb(214, 198, 172), 0.5)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bands = stretched_noise(nt, 0.0016, 0.03, 5.0)
    cloud = stretched_noise(nt, 0.006, 0.012, 3.0)
    tc = node(nt, "ShaderNodeTexCoord")
    mp = node(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.1, 0.9, 1.0)
    link(nt, tc.outputs["Object"], mp.inputs["Vector"])
    vor = node(nt, "ShaderNodeTexVoronoi", Scale=1.0, Randomness=1.0)
    link(nt, mp.outputs["Vector"], vor.inputs["Vector"])
    wn = node(nt, "ShaderNodeTexWhiteNoise")
    link(nt, vor.outputs["Position"], wn.inputs["Vector"])
    # a pore in about one cell in five, more of them in the darker bands
    present = smoothstep_node(nt, math_node(nt, "ADD", wn.outputs["Value"], math_node(nt, "MULTIPLY", bands, 0.3)), 1.03, 1.06)
    pore = math_node(nt, "MULTIPLY", present, math_node(nt, "SUBTRACT", 1.0, smoothstep_node(nt, vor.outputs["Distance"], 0.12, 0.3)))
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    lo, hi = ramp.color_ramp.elements
    lo.position, lo.color = 0.3, srgb(226, 212, 188)
    hi.position, hi.color = 0.75, srgb(188, 164, 130)
    link(nt, math_node(nt, "ADD", math_node(nt, "MULTIPLY", bands, 0.75), math_node(nt, "MULTIPLY", cloud, 0.25)), ramp.inputs[0])
    dark = node(nt, "ShaderNodeMix", _data_type="RGBA", _blend_type="MULTIPLY")
    link(nt, pore, dark.inputs["Factor"])
    link(nt, ramp.outputs[0], dark.inputs["A"])
    dark.inputs["B"].default_value = (0.8, 0.74, 0.66, 1)
    link(nt, dark.outputs["Result"], bsdf.inputs["Base Color"])
    link(nt, math_node(nt, "ADD", 0.42, math_node(nt, "MULTIPLY", pore, 0.4)), bsdf.inputs["Roughness"])
    b = node(nt, "ShaderNodeBump", Strength=1.0, Distance=1.0)
    link(nt, math_node(nt, "MULTIPLY", pore, -0.25), b.inputs["Height"])
    link(nt, b.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def shade_material():
    """Lamp shade: off-white fabric that lets warm light through."""
    m = bpy.data.materials.new("Bedside / lamp shade")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    d = node(nt, "ShaderNodeBsdfDiffuse")
    d.inputs["Color"].default_value = srgb(236, 226, 206)
    t = node(nt, "ShaderNodeBsdfTranslucent")
    t.inputs["Color"].default_value = srgb(240, 214, 170)
    mx = node(nt, "ShaderNodeMixShader", Fac=0.55)
    link(nt, d.outputs[0], mx.inputs[1])
    link(nt, t.outputs[0], mx.inputs[2])
    link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


M_PLASTER = mat("Wall / lime plaster", srgb(226, 220, 208), 0.85, 0.0, bump=(0.012, 0.5, 2.0))
M_STEP = mat("Art / tinted plaster plinth", srgb(214, 205, 192), 0.8, 0.0, bump=(0.4, 0.15, 0.2))
M_TRAY = mat("Entry / speckled stoneware", srgb(206, 198, 184), 0.3, 0.0, bump=(0.6, 0.06, 0.4),
             **{"Coat Weight": 0.5, "Coat Roughness": 0.08})
M_BRASS = mat("Entry / key brass", srgb(196, 160, 92), 0.32, 1.0, bump=(6.0, 0.05, 0.05))
M_STEEL = mat("Entry / nickel-plated steel", srgb(190, 190, 192), 0.22, 1.0)
M_PASS = mat("Entry / plain transit card", srgb(38, 104, 110), 0.35, 0.0, **{"Coat Weight": 0.4, "Coat Roughness": 0.15})
M_CANE = mat("Entry / white cane shaft", srgb(238, 238, 236), 0.3, 0.0, **{"Coat Weight": 0.6, "Coat Roughness": 0.1})
M_CANE_RED = mat("Entry / red cane section", srgb(190, 30, 34), 0.3, 0.0, **{"Coat Weight": 0.6, "Coat Roughness": 0.1})
M_RUBBER = mat("Entry / cane grip rubber", srgb(24, 24, 26), 0.75, 0.0, bump=(3.0, 0.25, 0.15))
M_VASE = mat("Entry / matte ceramic vase", srgb(168, 132, 108), 0.65, 0.0, bump=(0.3, 0.1, 0.4))
M_LINEN = linen_material(srgb(206, 196, 178))
M_BOOK = mat("Bedside / bookcloth", srgb(38, 52, 84), 0.85, 0.0, bump=(1.6, 0.35, 0.3))
M_TUMBLER = plain("Bedside / glass", (1, 1, 1, 1), 0.02, 0.0, **{"Transmission Weight": 1.0, "IOR": 1.5})
M_WATER = plain("Bedside / water", (1, 1, 1, 1), 0.0, 0.0, **{"Transmission Weight": 1.0, "IOR": 1.33})
M_LAMP_BASE = mat("Bedside / lamp base", srgb(92, 100, 96), 0.4, 0.0, bump=(0.4, 0.08, 0.4),
                  **{"Coat Weight": 0.4, "Coat Roughness": 0.1})
M_SHADE = shade_material()
M_SLATE = mat("Art / cleft slate", srgb(38, 40, 44), 0.5, 0.0, bump=(0.035, 0.9, 1.2))
M_TRAVERTINE = travertine_material()
M_LEAF = plain("Art / shadow leaf", srgb(30, 60, 30), 0.8)


def box(name, size, centre, m):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    return prop(name, bm, [m], centre, smooth_angle=10)


def slab_top(z_top, m, name="Surface"):
    return box(name, (3000, 2400, 40), (0, 0, z_top - 20), m)


def lying(o, axis_deg, z):
    """Turn a lathe (axis Z) onto its side: axis horizontal, pointing along azimuth axis_deg."""
    o.rotation_euler = (0, math.radians(90), math.radians(axis_deg))
    o.location.z = z
    return o


def key_mesh(seed=0):
    """A plain pin-tumbler house key, 2.4 mm thick: round bow with a hole, shoulder, cut blade, pointed tip."""
    import bmesh
    import random
    rnd = random.Random(seed + 11)
    top = [(10, 3.5), (14, 3.5), (14, 5.2), (16, 5.2), (16, 3.5)]
    cuts = []
    for cx in (21, 26, 31, 36):
        d = rnd.choice((0.8, 1.3, 1.8, 2.3))
        cuts += [(cx - 2.2, 3.5), (cx, 3.5 - d), (cx + 2.2, 3.5)]
    outline = [(10, -3.5), (14, -3.5), (14, -5.2), (16, -5.2), (16, -3.5), (42, -3.5), (46, -0.8), (43.5, 3.5)]
    outline += cuts[::-1] + top[::-1]
    outline += [(11.2 * math.cos(math.radians(a)), 11.2 * math.sin(math.radians(a))) for a in range(20, 341, 8)]
    cu = bpy.data.curves.new("key", "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    cu.extrude = 0.95
    cu.bevel_depth = 0.25
    cu.bevel_resolution = 2
    for pts in (outline, [(-4.5 + 3.0 * math.cos(a * math.pi / 16), 3.0 * math.sin(a * math.pi / 16)) for a in range(32)]):
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for pnt, (x, y) in zip(sp.points, pts):
            pnt.co = (x, y, 0, 1)
        sp.use_cyclic_u = True
    ob = bpy.data.objects.new("key tmp", cu)
    scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 1.2))
    return bm


def entry_set():
    """Hallway console in morning light: stoneware tray with keys, a plain transit card, a folded white cane."""
    slab_top(Z0, M_OAK, "Console / oak top")
    box("Wall", (3000, 20, 1600), (0, 330, Z0 + 700), M_PLASTER)
    # shallow tray with two loose house keys
    tray = lathe([(0, 0), (58, 0), (66, 1.5), (70, 6), (72, 13), (70.5, 14.2), (69, 13), (66.5, 7), (60, 4.2), (0, 4)], 128)
    tx, ty = 188, 88
    prop("Tray", tray, [M_TRAY], (tx, ty, Z0), 0)
    for i, (kx, ky, rot, km) in enumerate(((tx - 24, ty + 12, 12, M_BRASS), (tx + 22, ty - 20, 163, M_STEEL))):
        prop(f"Key {i}", key_mesh(seed=i), [km], (kx, ky, Z0 + 4.2), rot)
    prop("Transit card", rounded_slab(85.6, 54.0, 0.8, 3.2, 0.15), [M_PASS], (-186, -96, Z0), 24)
    # folded white cane: four 12.7 mm sections in a 2 x 2 bundle, rubber grip on one, red lowest section, elastic loop
    cx, cy, az = -40, 205, 8
    a = math.radians(az)
    nrm = Vector((-math.sin(a), math.cos(a), 0))
    alg = Vector((math.cos(a), math.sin(a), 0))
    r = 6.35
    for i, (side, lvl, m) in enumerate(((-1, 0, M_CANE), (1, 0, M_CANE), (-1, 1, M_CANE), (1, 1, M_CANE_RED))):
        tube = lathe([(0, 0), (r - 0.6, 0), (r, 0.6), (r, 299.4), (r - 0.6, 300), (0, 300)], 40)
        o = prop(f"Cane / section {i}", tube, [m], (0, 0, 0), 0)
        c = Vector((cx, cy, 0)) + nrm * side * r - alg * 150
        o.location = (c.x, c.y, 0)
        lying(o, az, Z0 + r + lvl * 11.0)
    grip = lathe([(0, 0), (9, 0), (10.5, 1.5), (11, 20), (10.2, 150), (10.6, 205), (9.5, 210), (0, 210)], 40)
    o = prop("Cane / grip", grip, [M_RUBBER], (0, 0, 0), 0)
    c = Vector((cx, cy, 0)) - nrm * r + alg * 150
    o.location = (c.x, c.y, 0)
    lying(o, az, Z0 + r + 11.0)
    tip = lathe([(0, 0), (9, 0), (11, 4), (11, 24), (9, 28), (0, 28)], 40)
    o = prop("Cane / roller tip", tip, [M_CANE], (0, 0, 0), 0)
    c = Vector((cx, cy, 0)) + nrm * r - alg * 178
    o.location = (c.x, c.y, 0)
    lying(o, az, Z0 + r + 11.0)
    band = lathe([(14.9, 0), (15.9, 0), (15.9, 9), (14.9, 9)], 48)
    o = prop("Cane / elastic loop", band, [M_ELASTIC], (0, 0, 0), 0)
    c = Vector((cx, cy, 0)) + alg * 60
    o.location = (c.x, c.y, 0)
    lying(o, az, Z0 + r + 5.5)
    vase = lathe([(0, 0), (30, 0), (46, 20), (52, 60), (44, 120), (26, 160), (22, 185), (25, 196), (22, 198), (19, 186),
                  (23, 160), (41, 120), (49, 60), (43, 22), (28, 4), (0, 4)], 96)
    prop("Vase", vase, [M_VASE], (-235, 230, Z0), 0)


def window_desk_set():
    """The everyday desk again, by a window with slatted blinds."""
    desk_set()
    box("Wall", (3000, 20, 1600), (0, 420, Z0 + 700), M_PLASTER)


def bedside_set():
    """Bedside table at night: linen runner, a closed book, a glass of water, a small lamp."""
    slab_top(Z0, M_LINEN, "Bedside / linen top")
    box("Wall", (3000, 20, 1600), (0, 300, Z0 + 700), M_PLASTER)
    bk = (-205, 150, Z0)
    prop("Book / back board", rounded_slab(140, 210, 2.5, 3.0, 0.5), [M_BOOK], bk, 12)
    o = prop("Book / pages", rounded_slab(134, 204, 24.0, 1.5, 0.2), [M_PAGES], bk, 12)
    o.location.z += 2.5
    o = prop("Book / front board", rounded_slab(140, 210, 2.5, 3.0, 0.5), [M_BOOK], bk, 12)
    o.location.z += 26.5
    a = math.radians(12)
    o = prop("Book / spine", rounded_slab(4.0, 210, 29.0, 1.0, 1.4), [M_BOOK], bk, 12)
    o.location = (bk[0] - 69 * math.cos(a), bk[1] - 69 * math.sin(a), Z0)
    gx, gy = 150, 60
    glass = lathe([(0, 0), (30, 0), (32, 1.5), (36, 110), (35.2, 111), (34.4, 110), (30.4, 5), (0, 5)], 96)
    prop("Glass", glass, [M_TUMBLER], (gx, gy, Z0), 0)
    water = lathe([(0, 0), (30.5, 0), (33.5, 78), (0, 78)], 96)
    prop("Glass / water", water, [M_WATER], (gx, gy, Z0 + 4.9), 0)
    lx, ly = 290, 250
    base = lathe([(0, 0), (48, 0), (52, 4), (50, 10), (30, 26), (16, 60), (13, 150), (13, 165), (0, 165)], 96)
    prop("Lamp / base", base, [M_LAMP_BASE], (lx, ly, Z0), 0)
    shade = lathe([(82, 150), (62, 300), (61, 300), (81, 150)], 128)
    prop("Lamp / shade", shade, [M_SHADE], (lx, ly, Z0), 0)
    state["lamp"] = Vector((lx, ly, Z0 + 215))


def slate_set():
    slab_top(Z0, M_SLATE, "Art / slate slab")
    box("Backdrop", (4000, 20, 2400), (0, 1400, Z0 + 1000), M_SLATE)


def travertine_set():
    slab_top(Z0, M_TRAVERTINE, "Art / travertine slab")


PALETTE = [["black", "grey", "white"], ["orange", "sage", "navy_petg"], ["silk_silver", "clear_petg", "two_tone"]]


def palette_set():
    """All nine colourways on three plaster plinth steps (the shot's own model is the grey one, front centre)."""
    box("Floor", (6000, 6000, 40), (0, 1000, Z0 - 20), M_STEP)
    box("Backdrop", (6000, 40, 3000), (0, 1500, Z0 + 1400), M_STEP)
    for j in (1, 2):
        box(f"Step {j}", (760, 900, 55 * j), (0, j * 235 - 105 + 450, Z0 + 55 * j / 2), M_STEP)
    for j, row in enumerate(PALETTE):
        for i, cw in enumerate(row):
            if (i, j) == (1, 0):
                continue
            off = Matrix.Translation(((i - 1) * 215, j * 235, j * 55))
            lo, up = COLOURWAYS[cw]
            for src, fk, lib in ((state["lower"], lo, MATS), (state["upper"], up, MATS), (state["nose"], lo, MATS_THIN)):
                o = src.copy()
                o.data = src.data.copy()
                o.data.materials.clear()
                o.data.materials.append(lib[fk])
                scene.collection.objects.link(o)
                o.matrix_world = off @ src.matrix_world
                o["qf_set"] = True
            for src in state["camera"]:
                o = src.copy()
                scene.collection.objects.link(o)
                o.matrix_world = off @ src.matrix_world
                o["qf_set"] = True


SETS = {"desk": desk_set, "maker": maker_set, "entry": entry_set, "window_desk": window_desk_set,
        "bedside": bedside_set, "slate": slate_set, "travertine": travertine_set, "palette": palette_set}


def direction(az_deg, el_deg):
    a, e = math.radians(az_deg), math.radians(el_deg)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def lamp(name, kind, energy, loc, target, colour=(1, 1, 1), **kw):
    l = bpy.data.lights.new(name, kind)
    l.energy = energy
    l.color = colour
    for k, v in kw.items():
        setattr(l, k, v)
    o = bpy.data.objects.new(name, l)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o["qf_set"] = True
    return o


def gobo(name, sun_dir, target, dist, bars, surround=None):
    """Flat shadow mask square to the sun: `bars` are (u, v, width, height) rectangles in mm that block light;
    `surround` (half-width, half-height) adds a wide opaque border round that opening."""
    import bmesh
    w = sun_dir.normalized()
    u = Vector((0, 0, 1)).cross(w).normalized()
    v = w.cross(u)
    if surround:
        hw, hh = surround
        big = 6000
        bars = list(bars) + [(-(hw + big / 2), 0, big, 2 * hh + 2 * big), (hw + big / 2, 0, big, 2 * hh + 2 * big),
                             (0, hh + big / 2, 2 * hw, big), (0, -(hh + big / 2), 2 * hw, big)]
    bm = bmesh.new()
    for cu, cv, bw, bh in bars:
        vs = [bm.verts.new(u * (cu + sx * bw / 2) + v * (cv + sy * bh / 2)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        bm.faces.new(vs)
    o = prop(name, bm, [M_LEAF], Vector(target) + w * dist, smooth_angle=10)
    o.visible_camera = False
    o.visible_glossy = False
    return o


def leaf_gobo(sun_dir, target, dist=1300, n=230, radius=780, seed=11):
    # leaves of 40-75 mm, as on a small-leaved shrub (olive, myrtle) close to the slab
    """Scattered leaf-shaped blades between the sun and the set: dappled shade."""
    import bmesh
    import random
    rng = random.Random(seed)
    w = sun_dir.normalized()
    u = Vector((0, 0, 1)).cross(w).normalized()
    v = w.cross(u)
    bm = bmesh.new()
    # leaves grow in clusters along twigs: pick a cluster centre, scatter leaves round it
    clusters = [(radius * math.sqrt(rng.random()), rng.uniform(0, 2 * math.pi)) for _ in range(max(1, n // 18))]
    for _ in range(n):
        cr, ct = rng.choice(clusters)
        ox, oy = rng.gauss(0, 55), rng.gauss(0, 55)
        c = u * (cr * math.cos(ct) + ox) + v * (cr * math.sin(ct) + oy) + w * rng.uniform(-120, 120)
        ln = rng.uniform(28, 60)
        wd = ln * rng.uniform(0.3, 0.42)
        rot = rng.uniform(0, 2 * math.pi)
        tilt = rng.uniform(0.55, 1.0)            # leaves are not square to the sun
        pts = []
        for k in range(16):
            t = 2 * math.pi * k / 16
            x = ln / 2 * math.cos(t)
            y = wd / 2 * math.sin(t) * (1 - 0.15 * math.cos(t)) * tilt * (abs(math.sin(t)) ** 0.25)
            pts.append(bm.verts.new(c + u * (x * math.cos(rot) - y * math.sin(rot)) + v * (x * math.sin(rot) + y * math.cos(rot))))
        bm.faces.new(pts)
    o = prop("Leaf canopy (shadow mask)", bm, [M_LEAF], Vector(target) + w * dist, smooth_angle=10)
    o.visible_camera = False
    o.visible_glossy = False
    return o


WARM_SUN = (1.0, 0.86, 0.68)
SKY = (0.72, 0.84, 1.0)
WARM_WHITE = (1.0, 0.76, 0.52)   # a 2700 K LED bulb, a little less orange than an incandescent filament
STUDIO_LIGHTS = ("Key softbox", "Fill scrim", "Rim strip", "Top diffuser", "On-axis fill")


def scene_light(kind, az, target, cam_loc):
    """Lighting for the promotional sets; replaces the studio rig for that shot."""
    for n in STUDIO_LIGHTS:
        l = bpy.data.lights.get(n)
        if l:
            l.energy = 0.0
    t = Vector(target)
    if kind == "morning":          # low sun through a six-pane window, cool skylight from the same side
        sd = direction(az - 55, 19)
        lamp("Morning sun", "SUN", 5.0, t + sd * 3000, t, WARM_SUN, angle=math.radians(0.8))
        bars = [(0, 0, 40, 1300)] + [(0, y, 900, 40) for y in (-230, 230)] + [(-470, 0, 140, 1400), (470, 0, 140, 1400)]
        gobo("Window (shadow mask)", sd, t + Vector((40, 40, 0)), 1400, bars, surround=(540, 700))
        lamp("Skylight", "AREA", 1.3e7, t + direction(az - 60, 45) * 1500, t, SKY, shape="RECTANGLE", size=1400, size_y=1000)
        lamp("Room bounce", "AREA", 0.35e7, t + direction(az + 60, 25) * 1400, t, (1.0, 0.93, 0.85), shape="RECTANGLE", size=1600, size_y=1200)
    elif kind == "blinds":         # afternoon sun through slatted blinds
        sd = direction(az - 62, 34)
        lamp("Afternoon sun", "SUN", 4.6, t + sd * 3000, t, (1.0, 0.9, 0.76), angle=math.radians(0.9))
        bars = [(0, y, 1500, 21) for y in range(-700, 701, 36)]
        gobo("Blinds (shadow mask)", sd, t, 1500, bars, surround=(750, 710))
        lamp("Skylight", "AREA", 1.6e7, t + direction(az - 50, 50) * 1500, t, SKY, shape="RECTANGLE", size=1400, size_y=1000)
        lamp("Room bounce", "AREA", 0.5e7, t + direction(az + 70, 30) * 1400, t, (1.0, 0.95, 0.9), shape="RECTANGLE", size=1600, size_y=1200)
    elif kind == "lamp":           # one tungsten lamp, a breath of blue dusk from the window side
        lamp("Lamp bulb", "POINT", 3.4e7, state["lamp"], t, WARM_WHITE, shadow_soft_size=22)
        lamp("Dusk window", "AREA", 0.3e7, t + direction(az - 95, 35) * 1500, t, (0.5, 0.64, 1.0), shape="RECTANGLE", size=1200, size_y=900)
    elif kind == "rake":           # a single strip grazing the stone from behind, a whisper of fill
        lamp("Raking strip", "AREA", 2.6e7, t + direction(az + 152, 24) * 900, t + Vector((0, 0, 4)), (1.0, 0.96, 0.9),
             shape="RECTANGLE", size=1100, size_y=70)
        lamp("Edge kicker", "AREA", 0.5e7, t + direction(az - 105, 20) * 1000, t, (0.8, 0.88, 1.0), shape="RECTANGLE", size=90, size_y=900)
        lamp("Soft fill", "AREA", 0.45e7, t + direction(az - 10, 60) * 1200, t, (1, 1, 1), shape="RECTANGLE", size=1400, size_y=1400)
        lamp("Backdrop wash", "AREA", 1.8e7, Vector((0, 700, t.z + 1100)), Vector((0, 1390, t.z + 300)), (0.85, 0.9, 1.0),
             shape="RECTANGLE", size=2600, size_y=300)
    elif kind == "dapple":         # high sun through leaves
        sd = direction(az - 140, 52)
        lamp("Sun", "SUN", 4.8, t + sd * 3000, t, (1.0, 0.92, 0.8), angle=math.radians(0.53))
        leaf_gobo(sd, t, dist=520, n=900, radius=560)
        lamp("Skylight", "AREA", 1.5e7, t + Vector((200, -300, 1500)), t, SKY, shape="RECTANGLE", size=1800, size_y=1800)


def set_scene(kind, az):
    """Studio sweep, or a staged set built from generic props."""
    for o in list(scene.objects):
        if o.get("qf_set"):
            bpy.data.objects.remove(o, do_unlink=True)
    old = bpy.data.objects.get("Studio sweep")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    if not kind:
        build_sweep(az)
    else:
        SETS[kind]()


cam_data = bpy.data.cameras.new("Product camera")
cam = bpy.data.objects.new("Product camera", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.sensor_width = 36.0
cam_data.lens = 100.0
cam_data.clip_start = 5
cam_data.clip_end = 20000
cam_data.dof.use_dof = True


def visible_points():
    bpy.context.view_layer.update()      # matrices must reflect this shot's part placement
    pts = []
    for o in state["objs"]:
        if o.hide_render:
            continue
        mw = o.matrix_world
        vs = o.data.vertices
        step = max(1, len(vs) // 3000)
        pts += [mw @ vs[i].co for i in range(0, len(vs), step)]
    return pts


def frame(az, el, target, fill, aspect, lens=100.0, fstop=11.0, focus=None):
    """Place the camera on a sphere around target and back it off until the product spans `fill` of the width."""
    cam_data.lens = lens
    t = Vector(target)
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    if el > 89:
        d = Vector((0, -1e-4, 1)).normalized()
    pts = visible_points()
    dist = 800.0
    for it in range(7):
        cam.location = t + d * dist
        cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        inv = cam.matrix_world.inverted()
        half_w = cam_data.sensor_width / 2 / lens
        xs, ys = [], []
        for p in pts:
            q = inv @ p
            xs.append(q.x / -q.z / half_w)
            ys.append(q.y / -q.z / (half_w / aspect))
        span_w = max(xs) - min(xs)
        span_h = max(ys) - min(ys)
        need = max(span_w / (2 * fill), span_h / (2 * 0.82))
        if it == 6:
            break          # keep xs, ys of the final camera position for the recentring below
        dist *= need
    # recentre: shift the lens so the product's bounding box is centred
    cx = (max(xs) + min(xs)) / 2
    cy = (max(ys) + min(ys)) / 2
    cam_data.shift_x = cx / 2 * (1.0)
    cam_data.shift_y = cy / 2 / aspect
    cam_data.dof.focus_distance = ((Vector(focus) if focus else t) - cam.location).length
    cam_data.dof.aperture_fstop = fstop
    return dist


COVER_SEAT = 0.155  # mm: the CAD files keep the cover 0.16 mm above the rim; seated, all but 5 microns of it close


def render(path, w, h):
    scene.render.resolution_x = int(w * SCALE)
    scene.render.resolution_y = int(h * SCALE)
    scene.render.resolution_percentage = 100
    scene.render.use_border = bool(BORDER)
    scene.render.use_crop_to_border = bool(BORDER)
    if BORDER:
        scene.render.border_min_x, scene.render.border_min_y, scene.render.border_max_x, scene.render.border_max_y = BORDER
    scene.render.filepath = str(path)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {path} {time.time() - t0:.0f}s", flush=True)


# --------------------------------------------------------------------------- shots
# name: (model, colourway, az, el, target, fill, cover_lift, w, h, extra)
FRONT_BAR = (0, -45, -2)
SHOTS = {
    # v0.4 studio set (replaces assets/renders/01-07), in the grey filament of the printed earlier prototype
    "01_hero": ("v04", "black", -38, 26, (0, 22, -6), 0.70, 0, 1800, 1200, dict(focus=(-40, -50, 0), fstop=13)),
    "02_front": ("v04", "grey", 0, 7, (0, 10, -6), 0.74, 0, 2400, 1400, dict(focus=(0, -50, 0), fstop=16)),
    "03_side": ("v04", "grey", -90, 9, (0, 28, -8), 0.74, 0, 2400, 1300, dict(focus=(-90, 28, -8), fstop=16)),
    "04_top": ("v04", "grey", 0, 90, (0, 28, -8), 0.62, 0, 2000, 1800, dict(fstop=16)),
    "05_rear": ("v04", "grey", 148, 27, (0, 22, -6), 0.70, 0, 2400, 1600, dict(focus=(0, 60, 0), fstop=13)),
    "06_detail": ("v04", "grey", -32, 14, (-62, -50, 2), None, 0, 2400, 1600, dict(width=62, fstop=11)),
    # the printed parts as they come off the plate: cover set down behind the open shell, no camera parts fitted
    "07_open_housing": ("v04", "grey", -36, 34, (0, 60, -10), 0.72, 0, 2400, 1600,
                        dict(focus=(-40, -50, 0), fstop=13, cover_beside=(-14, 205, 0), bare=True)),
    # macro studies of the print surface
    "macro_layers": ("v04", "grey", -80, 6, (-90, 40, -6), None, 0, 2400, 1600, dict(width=30, fstop=5.6, displace=True, samples=192)),
    "macro_top_skin": ("v04", "grey", -20, 50, (-40, -47, 12.2), None, 0, 2400, 1600, dict(width=34, fstop=16, displace=True, samples=192)),
    "macro_clear_petg": ("v04", "clear_petg", -32, 14, (-62, -50, 2), None, 0, 2400, 1600, dict(width=62, fstop=8)),
    # v0.5 ToF housings
    "v05_center_front": ("v05_center", "grey", -22, 12, (0, 10, -6), 0.70, 0, 2400, 1600, dict(focus=(0, -54, 4), fstop=13)),
    "v05_center_window": ("v05_center", "grey", -10, 6, (-2.5, -54, 4), None, 0, 2400, 1600, dict(width=40, fstop=11)),
    "v05_corner_gy530_front": ("v05_corner_gy530", "grey", 30, 12, (0, 10, -6), 0.70, 0, 2400, 1600, dict(focus=(70, -45, 4), fstop=13)),
    "v05_corner_pololu_front": ("v05_corner_pololu", "grey", 30, 12, (0, 10, -6), 0.70, 0, 2400, 1600, dict(focus=(70, -45, 4), fstop=13)),
}
# staged sets with generic props modelled in this script, with the printed grey part
SHOTS["08_everyday_desk"] = ("v04", "grey", -41.6, 38, (0, 17, -10), None, 0, 2400, 1600, dict(width=560, fstop=11, focus=(0, -20, -10), scene="desk"))
SHOTS["09_maker_workbench"] = ("v04", "grey", -41.8, 40, (0, 20, -8), None, 0, 2400, 1600, dict(width=560, fstop=11, focus=(0, -20, -10), scene="maker"))
for cw in COLOURWAYS:
    SHOTS[f"colour_{cw}"] = ("v04", cw, -38, 26, (0, 22, -6), 0.70, 0, 1800, 1200, dict(focus=(-40, -50, 0), fstop=13))

# promotional sets: lifestyle scenes (10-12) and art-directed stills; all props generic, modelled in this script
SHOTS["10_entryway_morning"] = ("v04", "grey", -30, 21, (0, -18, -8), None, 0, 2400, 1600,
                                dict(width=430, fstop=8, scene="entry", light="morning", world=((0.75, 0.85, 1.0), 0.1), exposure=-0.7, clamp_direct=20.0))
SHOTS["11_window_desk"] = ("v04", "grey", -41.6, 34, (0, 10, -10), None, 0, 2400, 1600,
                           dict(width=540, fstop=8, scene="window_desk", light="blinds", world=((0.8, 0.88, 1.0), 0.12), exposure=-0.75))
SHOTS["12_bedside_night"] = ("v04", "black", 22, 17, (0, -20, -6), None, 0, 2400, 1600,
                             dict(width=400, fstop=4, scene="bedside", light="lamp", world=((0.3, 0.42, 0.8), 0.035), exposure=-1.0, relief=0.15))
SHOTS["art_slate"] = ("v04", "orange", -48, 12, (0, 0, -6), None, 0, 2400, 1600,
                      dict(width=300, fstop=8, scene="slate", light="rake", world=((0.6, 0.7, 1.0), 0.08), sss=0.0))
SHOTS["art_dappled"] = ("v04", "sage", 0, 89.9, (0, 28, -8), None, 0, 2400, 1600,
                        dict(width=330, fstop=11, scene="travertine", light="dapple", world=((0.75, 0.85, 1.0), 0.12)))
SHOTS["art_palette"] = ("v04", "grey", -27, 23, (0, 225, 30), None, 0, 2400, 1600,
                        dict(width=860, fstop=16, scene="palette"))

SUBDIR = {"v05": "v0.5", "colour": "colours", "macro": "macros", "08_": "../scenes", "09_": "../scenes",
          "10_": "../scenes", "11_": "../scenes", "12_": "../scenes", "art_": "../promo"}


def out_path(name):
    sub = next((v for k, v in SUBDIR.items() if name.startswith(k)), "")
    return OUT / sub / f"{name}.png"


def main():
    manifest_path = OUT / "print_renders_manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {"images": {}}
    loaded = None
    for name, (model, cw, az, el, target, fill, lift, w, h, extra) in SHOTS.items():
        if ONLY and name not in ONLY and not any(name.startswith(o.rstrip("*")) for o in ONLY if o.endswith("*")):
            continue
        if loaded != model:
            spec = load_model(model)
            loaded = model
        apply_colourway(cw)
        up = state["upper"]
        up.rotation_euler = (0, 0, 0)
        up.location = (0, 0, lift if lift else -COVER_SEAT)
        if "cover_beside" in extra:      # resting on its flat underside next to the shell
            bx, by, brot = extra["cover_beside"]
            up.location = (bx, by, Z0 - min(v.co.z for v in up.data.vertices))
            up.rotation_euler = (0, 0, math.radians(brot))
        for o in state["camera"]:
            o.hide_render = bool(extra.get("bare"))
        set_scene(extra.get("scene"), az)
        target = Vector(target)
        if fill is None:   # macro: fixed field width in mm at the target
            cam_data.lens = 100.0
            a, e = math.radians(az), math.radians(el)
            d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
            dist = extra["width"] / (cam_data.sensor_width / cam_data.lens)
            cam.location = target + d * dist
            cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
            cam_data.shift_x = cam_data.shift_y = 0
            cam_data.dof.focus_distance = dist
            cam_data.dof.aperture_fstop = extra.get("fstop", 8)
        else:
            frame(az, el, target, fill, w / h, fstop=extra.get("fstop", 11), focus=extra.get("focus"))
        if extra.get("light"):
            scene_light(extra["light"], az, target, cam.location)
        else:
            light_rig(az, target, cam.location)
        scene.view_settings.exposure = extra.get("exposure", -1.35)
        wcol, wstr = extra.get("world", ((0.62, 0.62, 0.62), 0.12))
        world.node_tree.nodes["Background"].inputs["Color"].default_value = (*wcol, 1)
        world.node_tree.nodes["Background"].inputs["Strength"].default_value = wstr
        set_lod(cam_data.sensor_width / (cam_data.lens * int(w * SCALE)))
        set_print_look(extra.get("relief", 1.0), extra.get("sss", 1.0))
        displace = bool(extra.get("displace")) and not arg("--nodisp", False, True)
        set_displacement(displace)
        # Metal drops parts of adaptively subdivided meshes (Blender 5.3); displaced close-ups render on the CPU
        scene.cycles.device = "CPU" if displace else GPU_DEVICE
        scene.cycles.samples = SAMPLES if PREVIEW else extra.get("samples", SAMPLES)
        scene.cycles.sample_clamp_direct = extra.get("clamp_direct", 0.0)
        p = out_path(name)
        p.parent.mkdir(parents=True, exist_ok=True)
        render(p, w, h)
        manifest["images"][os.path.normpath(os.path.relpath(p, ROOT))] = {
            "model": MODELS[model]["label"],
            "geometry": {k: {"file": MODELS[model][k], "sha256_16": sha(ROOT / MODELS[model][k])} for k in ("lower", "upper")},
            "colourway": {"lower": FILAMENTS[COLOURWAYS[cw][0]]["label"], "cover": FILAMENTS[COLOURWAYS[cw][1]]["label"]},
            "fabricated": False,
            "camera": {"lens_mm": cam_data.lens, "f_stop": cam_data.dof.aperture_fstop,
                       "distance_mm": round((cam.location - target).length, 1)},
            "cover": "set down beside the shell" if "cover_beside" in extra else "seated on the rim",
            "true_displacement": bool(extra.get("displace")),
            "samples": scene.cycles.samples,
            "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        }
        if not PREVIEW:      # after every image, so an interrupted run keeps what it finished
            manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    manifest.update({
        "renderer": f"Blender {bpy.app.version_string} Cycles, AgX",
        "print_model": {"layer_mm": LAYER, "line_width_mm": LINE, "first_layer_z_mm": Z0,
                        "orientation": "lower shell open side up, cover flat (as in design/v0.5-tof/README.md)"},
        "provenance": "Rendered from the committed STL/Blender geometry. Not photographs: none of these housings "
                      "(v0.4, v0.5) has been fabricated. The grey filament matches the printed earlier prototype; "
                      "every colourway is a visualisation of how the part would look printed.",
    })
    if not PREVIEW:
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")


main()
