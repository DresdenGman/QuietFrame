"""Blender (5.3, headless) scene + renders for QuietFrame v0.5-tof.
Run from repo root:
  blender --background --factory-startup --python design/v0.5-tof/render_tof.py [-- OUTPUT_DIR]
OUTPUT_DIR defaults to this folder (the GY-530 build); use variant_pololu_3692 for the Pololu variant.
Reads the STLs written by build_tof_mount.py; writes QuietFrame_v0.5_tof.blend and renders/*.png.
"""
import bpy, json, math, sys
from pathlib import Path
from mathutils import Vector, Matrix

HERE = Path(__file__).resolve().parent
if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 1:
    HERE = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
OUT = HERE / "renders"; OUT.mkdir(exist_ok=True)
rep = json.loads((HERE / "tof_report.json").read_text())
PR = rep["params"]
M = Matrix(rep["frame_world"])
t = Vector(rep["section_plane"]["normal"]); sc = Vector(rep["section_plane"]["origin"])
n_out = Vector((M[0][1], M[1][1], M[2][1])) * -1      # local +Y is inward

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'; scene.unit_settings.scale_length = 0.001; scene.unit_settings.length_unit = 'MILLIMETERS'

def mat(name, rgb, rough=0.5, metal=0.0, alpha=1.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = 0.6
    return m

M_SHELL = mat("Shell / PETG grey", (0.36, 0.39, 0.42), 0.45)
M_COVER = mat("Cover / PETG grey light", (0.55, 0.57, 0.6), 0.45)
M_PCB = mat("Carrier PCB green", (0.05, 0.32, 0.12), 0.35)
M_SENSOR = mat("ToF sensor black", (0.02, 0.02, 0.02), 0.2)
M_CRADLE = mat("Cradle highlight", (0.85, 0.45, 0.08), 0.5)
M_ENV = mat("Keep-out envelope", (0.2, 0.45, 0.9), 0.5, alpha=0.35)

col = bpy.data.collections.new("v0.5_tof"); scene.collection.children.link(col)
def imp(fname, name, material):
    bpy.ops.wm.stl_import(filepath=str(HERE / fname))
    o = bpy.context.selected_objects[0]; o.name = name
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o); o.data.materials.append(material)
    return o

lower = imp("housing_lower_tof.stl", "Housing_v05tof / lower (ToF window + cradle)", M_SHELL)
_up = "housing_upper_tof.stl" if (HERE / "housing_upper_tof.stl").exists() else "housing_upper.stl"
upper = imp(_up, "Housing_v05tof / upper cover (roof relieved over the ToF pocket)" if "tof" in _up else "Housing_v04 / upper cover (unchanged)", M_COVER)
board = imp("ref_tof_board_envelope.stl", f"REF / {PR['board_label']} envelope {PR['board_w']}x{PR['board_h']}x{PR['pcb_t'] + PR['comp_h']:.2f}", M_PCB)
sensor = imp("ref_tof_sensor.stl", "REF / ToF sensor package 4.4x2.4x1.0", M_SENSOR)
cradle = imp("ref_tof_cradle_only.stl", "REF / cradle (already merged into lower)", M_CRADLE)
xiao = imp("ref_xiao_sense_envelope.stl", "KEEP_OUT / XIAO-class board (orig part 76 bbox)", M_ENV)
bat = imp("ref_battery_envelope.stl", "KEEP_OUT / LiPo 400mAh 36x17x7.8", M_ENV)
cradle.hide_render = True

# lighting / world
world = bpy.data.worlds.new("w"); scene.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.955, 0.945, 0.92, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.9
for loc, e in (((-150, -250, 220), 2.5e6), ((200, -120, 80), 1.2e6), ((0, 200, 150), 0.8e6)):
    L = bpy.data.lights.new("area", 'AREA'); L.energy = e; L.size = 120
    ob = bpy.data.objects.new("light", L); ob.location = loc; scene.collection.objects.link(ob)
    ob.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); scene.collection.objects.link(cam); scene.camera = cam
cam_d.clip_end = 5000
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 48; scene.cycles.use_denoising = True
scene.view_settings.view_transform = 'AgX'
scene.render.film_transparent = False

def shoot(fname, loc, target, ortho=None, lens=50, res=(1800, 1100)):
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    if ortho:
        cam_d.type = 'ORTHO'; cam_d.ortho_scale = ortho
    else:
        cam_d.type = 'PERSP'; cam_d.lens = lens
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath = str(OUT / fname)
    bpy.ops.render.render(write_still=True)
    print("RENDERED", fname)

xiao.hide_render = True; bat.hide_render = True
# 1) full front, orthographic
shoot("01_front_full.png", (0, -400, 3), (0, 0, 3), ortho=200)
# 2) front close-up of the right-hand corner: camera bore vs ToF window
w = sc + n_out * 0
shoot("02_front_tof_window_closeup.png", tuple(w + n_out * 120 + Vector((0, 0, 15))), tuple(w), lens=120)
# 3) three-quarter hero with cover lifted to show the cradle
upper.location.z += 25
if PR["placement"] == "center":
    shoot("03_cover_lifted_cradle.png", (55, -150, 105), (-2, -50, 5), lens=75)
else:
    shoot("03_cover_lifted_cradle.png", (170, -170, 140), (60, -40, 5), lens=70)
upper.location.z -= 25

# 4) section through the sensor axis (plane normal = wall tangent); cut away the centre side
cutter = bpy.data.objects.new("SECTION_CUTTER", bpy.data.meshes.new("c"))
import bmesh
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(cutter.data); bm.free()
scene.collection.objects.link(cutter)
cutter.scale = (400, 400, 400)
rot = t.to_track_quat('X', 'Z').to_matrix().to_4x4()
cutter.matrix_world = Matrix.Translation(sc - t * 200) @ rot @ Matrix.Diagonal((400, 400, 400, 1))
cutter.hide_render = True; cutter.hide_viewport = True
for o in (lower, upper, board, sensor, bat):
    md = o.modifiers.new("section", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = cutter; md.solver = 'EXACT'
bat.hide_render = False
side = sc - t * 70
shoot("04_section_sensor_pocket.png", tuple(side + Vector((0, 0, 4))), tuple(sc + Vector((0, 4, 0))), ortho=34, res=(1600, 1200))
shoot("05_section_wide_with_battery.png", tuple(sc - t * 120 + Vector((0, 40, 60))), tuple(sc + Vector((0, 20, -2))), lens=45, res=(1600, 1100))
# keep the .blend editable: leave section modifiers but disable them in viewport/render by default
for o in (lower, upper, board, sensor, bat):
    o.modifiers["section"].show_viewport = False; o.modifiers["section"].show_render = False
xiao.hide_render = False; bat.hide_render = False
scene.render.filepath = "//renders/"   # relative path inside the saved scene
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "QuietFrame_v0.5_tof.blend"), compress=True)
print("SAVED blend")
