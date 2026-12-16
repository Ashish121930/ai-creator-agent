# "Why does a pressure cooker whistle?" — vertical 3D explainer reel (1080x1920, 24 fps, ~60 s). Cycles CPU, headless.
# Usage: blender -b -P cooker_reel.py -- START END OUTDIR [SAMPLES] [TIMELINE_JSON] [SCALE%]
import bpy, sys, math, random, json
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1", "1", "/tmp/out"]
FS, FE, OUT = int(argv[0]), int(argv[1]), argv[2]
SAMPLES = int(argv[3]) if len(argv) > 3 else 40
TL = json.load(open(argv[4] if len(argv) > 4 else "reel_cooker/timeline.json"))
PCT = int(argv[5]) if len(argv) > 5 else 100
B = TL["starts"] + [TL["ends"][-1]]          # B[0..7]: beat start times (B[7] = last beat end)
FPS = 24
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES
S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 5; S.cycles.glossy_bounces = 3; S.cycles.transparent_max_bounces = 6
S.render.resolution_x, S.render.resolution_y = 1080, 1920; S.render.resolution_percentage = PCT; S.render.fps = FPS
S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 93
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Punchy'; S.render.film_transparent = False
S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .02
COL = bpy.context.collection
def lerp(a, b, u): return a + (b - a) * u
def cl(x, a=0., b=1.): return max(a, min(b, x))
def k(t, a, b): return cl((t - a) / (b - a)) if b != a else 1.
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ei(x): x = cl(x); return x ** 3
def tri(x): return abs(((x % 2) + 2) % 2 - 1)
# ---------------- materials ----------------
def mat(name, col, metal=0., rough=.5, emit=None, es=0., noise=None, clear=0., alpha=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    if clear: b.inputs["Coat Weight"].default_value = clear
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = es
    if noise:
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = noise[0]
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = noise[1]; nz.inputs["Detail"].default_value = 10
        cr = nt.nodes.new("ShaderNodeMapRange"); cr.inputs["To Min"].default_value = rough * .55; cr.inputs["To Max"].default_value = min(1, rough * 1.6)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Value"]); nt.links.new(cr.outputs["Result"], b.inputs["Roughness"])
    return m
def setm(m, name, v): m.node_tree.nodes["Principled BSDF"].inputs[name].default_value = v
STEEL = mat("steel", (.78, .79, .81), 1, .26, noise=((1, 1, 60), 40, 0)); BRUSH = mat("brush", (.70, .71, .74), 1, .34, noise=((60, 1, 1), 60, 0))
DARK = mat("dark", (.03, .032, .036), .8, .35); BLACK = mat("black", (.012, .012, .014), 0, .45, clear=.5)
GLASS = mat("glass", (.012, .013, .016), 0, .08, clear=1.); GOLD = mat("gold", (1., .72, .2), 1, .2, emit=(1, .6, .1), es=.6)
RED = mat("red", (.7, .04, .03), .3, .3, clear=.6); RUBBER = mat("rubber", (.45, .06, .05), 0, .55); GREEN = mat("green", (.1, .55, .08), 0, .45, emit=(.1, .6, .05), es=.3)
CARROT = mat("carrot", (.95, .38, .04), 0, .5); POTATO = mat("potato", (.78, .6, .32), 0, .65)
FLAME = mat("flame", (.3, .5, 1), 0, .5, emit=(.3, .55, 1), es=5, alpha=.8)
STEAM = mat("steam", (.95, .97, 1), 0, 1, emit=(.8, .88, 1), es=.25, alpha=.11)
BUB = mat("bub", (.9, .95, 1), 0, .1, emit=(.7, .85, 1), es=.5, alpha=.4)
WATER = mat("water", (.1, .4, .95), 0, .08, emit=(.04, .25, .9), es=.55, alpha=.55)
PRES = mat("pres", (.4, .85, 1), 0, .4, emit=(.3, .8, 1), es=14); JETM = mat("jet", (.9, .97, 1), 0, .5, emit=(.8, .95, 1), es=16)
SEC = mat("sec", (.5, .62, .8), .7, .32, noise=((1, 1, 1), 30, 0)); SECD = mat("secd", (.07, .09, .13), .5, .5)
CAND = mat("candle", (.92, .86, .7), 0, .6); CFL = mat("cfl", (1, .7, .25), 0, .5, emit=(1, .6, .15), es=40)
IRON = mat("iron", (.1, .09, .085), .85, .5, noise=((1, 1, 1), 14, 0)); IRONL = mat("ironl", (.2, .17, .15), .9, .38, noise=((1, 1, 1), 18, 0))
WOOD = mat("wood", (.3, .17, .08), 0, .55, noise=((1, 12, 1), 25, 0)); STONE = mat("stone", (.035, .036, .04), 0, .22, clear=.4)
HAZE = mat("haze", (1, 1, 1), 0, 1, emit=(1, .85, .6), es=1.2, alpha=.25)
def finish(o, m, smooth=True, parent=None):
    o.data.materials.append(m)
    if smooth: bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def box(name, size, loc, m, bevel=.01, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = size; bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    if bevel: md = o.modifiers.new("b", 'BEVEL'); md.width = bevel; md.segments = 2; md.limit_method = 'ANGLE'
    if parent: o.parent = parent
    return o
def cyl(name, r, d, loc, m, rot=(0, 0, 0), v=48, parent=None, caps='NGON'):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=v, end_fill_type=caps); o = bpy.context.object; o.name = name
    return finish(o, m, True, parent)
def sph(name, r, loc, m, parent=None, seg=16, scale=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2); o = bpy.context.object; o.name = name
    if scale: o.scale = scale
    return finish(o, m, True, parent)
def tor(name, R, r, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=48, minor_segments=12); o = bpy.context.object; o.name = name
    return finish(o, m, True, parent)
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); COL.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e
def light(name, kind, loc, energy, col, size=1., rot=(0, 0, 0), spot=None):
    bpy.ops.object.light_add(type=kind, location=loc, rotation=rot); l = bpy.context.object; l.name = name; l.data.energy = energy; l.data.color = col
    if kind == 'AREA': l.data.size = size
    if kind in ('POINT', 'SPOT'): l.data.shadow_soft_size = size
    if spot: l.data.spot_size = spot
    return l
def far(o): o.location = (0, 0, -300)
OXC, OXP = 300.0, 600.0
# ================= WORLD A: kitchen stove + cut-away cooker =================
box("counter", (60, 40, .3), (0, 8, -.15), STONE, 0)
STOVE = box("stove", (3.4, 3.0, .42), (0, 0, .21), GLASS, .03)
tor("burner", .76, .055, (0, 0, .46), DARK); tor("burner2", .5, .04, (0, 0, .46), DARK)
for i, (sz, loc) in enumerate([((2.6, .08, .1), (0, 0, .72)), ((.08, 2.6, .1), (0, 0, .72)), ((2.6, .08, .1), (0, .7, .72)), ((.08, 2.6, .1), (.7, 0, .72))]): box(f"grate{i}", sz, loc, DARK, .01)
FL = []
for i in range(30):
    a = i / 30 * 2 * math.pi; rr = .76 if i % 2 else .5
    bpy.ops.mesh.primitive_cone_add(radius1=.045, radius2=.004, depth=1, location=(math.cos(a) * rr, math.sin(a) * rr, .6), vertices=12); fo = bpy.context.object; fo.name = f"fl{i}"; finish(fo, FLAME); FL.append(fo)
COOK = empty("COOK", (0, 0, .8))
CUT = box("cutter", (3.4, 1.4, 1.5), (0, -.8, .18 + .75), DARK, 0, parent=COOK); CUT.hide_render = True; CUT.display_type = 'WIRE'
def bcut(o):
    md = o.modifiers.new("cut", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = CUT; md.solver = 'EXACT'
body = cyl("body", 1.0, 1.15, (0, 0, .575), STEEL, v=72, parent=COOK, caps='NOTHING')
sol = body.modifiers.new("s", 'SOLIDIFY'); sol.thickness = .07; sol.offset = -1; bcut(body)
cyl("floor", .97, .14, (0, 0, .07), BRUSH, v=72, parent=COOK)
rim = tor("rim", .965, .045, (0, 0, 1.13), BRUSH, parent=COOK)
WL = .55
wat = cyl("water", .93, WL - .12, (0, 0, .12 + (WL - .12) / 2), WATER, v=72, parent=COOK); bcut(wat)
box("hdlL", (.5, .22, .14), (-1.26, 0, .95), BLACK, .03, parent=COOK); box("hdlR", (.5, .22, .14), (1.26, 0, .95), BLACK, .03, parent=COOK)
for sx in (-1, 1): box(f"hdlP{sx}", (.12, .2, .24), (sx * 1.02, 0, .93), BRUSH, .015, parent=COOK)
for i, (x, y, rz) in enumerate([(-.45, .25, 20), (-.05, .4, 80), (.4, .3, 150)]):
    cyl(f"carrot{i}", .09, .5, (x, y, .24), CARROT, rot=(0, math.radians(90), math.radians(rz)), v=20, parent=COOK)
for i, (x, y) in enumerate([(-.2, -.02), (.3, .0), (.1, .62)]):
    sph(f"pot{i}", .2, (x, y, .3), POTATO, parent=COOK, seg=14, scale=(1, .85, .8))
LID = empty("LID", (0, 0, 1.15), parent=COOK)
cyl("lidD", 1.07, .09, (0, 0, .045), STEEL, v=72, parent=LID); sph("lidDome", 1.0, (0, 0, .08), STEEL, parent=LID, seg=40, scale=(1, 1, .17))
tor("lidRim", 1.05, .035, (0, 0, .045), BRUSH, parent=LID)
box("lidH", (1.5, .17, .13), (0, -.12, .44), BLACK, .03, parent=LID)
for sx in (-1, 1): box(f"lidP{sx}", (.13, .13, .24), (sx * .55, -.12, .33), BRUSH, .015, parent=LID)
cyl("vent", .09, .32, (0, .5, .36), BRUSH, v=24, parent=LID); cyl("ventB", .15, .06, (0, .5, .22), STEEL, v=24, parent=LID)
WGT = empty("WGT", (0, .5, .62), parent=LID)
cyl("wgt", .2, .2, (0, 0, 0), DARK, v=40, parent=WGT); cyl("wgtR", .225, .035, (0, 0, -.06), BRUSH, v=40, parent=WGT); cyl("wgtT", .1, .04, (0, 0, .11), BRUSH, v=24, parent=WGT)
cyl("plug", .07, .12, (.58, -.12, .28), RED, v=24, parent=LID); cyl("plugB", .11, .05, (.58, -.12, .22), BRUSH, v=24, parent=LID)
box("weak", (.34, .09, .05), (-.78, -.5, .09), DARK, .005, rot=(0, 0, math.radians(-30)), parent=LID)
# lights A
LA_KEY = light("keyA", 'AREA', (-4, -7, 7), 2600, (1, .8, .6), 3.5, rot=(math.radians(62), 0, math.radians(-28)))
LA_RIM = light("rimA", 'AREA', (5, 4, 5), 2400, (.5, .7, 1), 3, rot=(math.radians(-40), math.radians(30), math.radians(150)))
LA_FILL = light("fillA", 'AREA', (4, -6, 2), 500, (.9, .9, 1), 3, rot=(math.radians(80), 0, math.radians(25)))
LA_HEAT = light("heatA", 'POINT', (0, -.3, .55), 0, (1, .55, .2), .4)
LA_IN = light("inA", 'POINT', (0, 0, 1.3), 0, (1, .6, .3), .5)
LA_TOP = light("topA", 'SPOT', (0, -2, 7), 4500, (1, .9, .8), .5, rot=(math.radians(15), 0, 0), spot=math.radians(40))
# bokeh backdrop
BR = random.Random(3)
for i in range(34):
    sph(f"bk{i}", BR.uniform(.1, .26), (BR.uniform(-14, 14), BR.uniform(10, 16), BR.uniform(.5, 9)), mat(f"bk{i}", (1, .8, .5), 0, .5, emit=BR.choice([(1, .7, .35), (1, .85, .6), (.5, .75, 1)]), es=BR.uniform(4, 11)), seg=8)
# particle pools A
SA = [sph(f"sa{i}", .075, (0, 0, -300), STEAM, seg=14) for i in range(90)]
SAV = [(BR.random(), BR.random(), BR.random(), BR.uniform(.5, 1.2), BR.uniform(0, 6.28)) for _ in SA]
BB = [sph(f"bb{i}", .04, (0, 0, -300), BUB, seg=8) for i in range(28)]
# ================= WORLD C: lid cross-section (blueprint look) =================
C = OXC
box("cback", (60, .3, 30), (C + 6, 1.6, -1), mat("cb", (.015, .03, .06), 0, .9, emit=(.02, .06, .13), es=.8), 0)
for i in range(-6, 24): box(f"gv{i}", (.012, .02, 30), (C + i * 1.5 - 2, 1.4, -1), mat(f"gvm{i}", (.1, .3, .6), 0, .5, emit=(.1, .35, .8), es=.7), 0)
for j in range(-10, 10): box(f"gh{j}", (60, .02, .012), (C + 6, 1.4, j * 1.5 - 1), mat(f"ghm{j}", (.1, .3, .6), 0, .5, emit=(.1, .35, .8), es=.7), 0)
def plate(x0, x1): box(f"pl{x0}", (x1 - x0, 2.0, .3), (C + (x0 + x1) / 2, 0, -.15), SEC, .012)
plate(-5, -.35); plate(.35, 5.4); plate(6.6, 12.25)
box("chamber", (60, .1, 3.0), (C + 6, 1.2, -1.85), SECD, 0)                         # back wall of chamber
box("liquid", (60, 2.0, .2), (C + 6, 0, -3.4), mat("liq", (.05, .25, .7), 0, .1, emit=(.03, .2, .7), es=1.2, alpha=.6), 0)
# vent (x=0)
for sx in (-1, 1): box(f"vw{sx}", (.13, 2.0, 1.0), (C + sx * .285, 0, .2), SEC, .008)
VWT = empty("VWT", (C, 0, .0))
box("wcapT", (1.3, 1.9, .2), (0, 0, .85), DARK, .02, parent=VWT)
for sx in (-1, 1): box(f"wskirt{sx}", (.16, 1.9, .4), (sx * .57, 0, .55), DARK, .015, parent=VWT)
box("wglow", (1.3, 1.92, .03), (0, 0, .735), mat("wg", (.3, .8, 1), 0, .5, emit=(.3, .8, 1), es=0), 0, parent=VWT)
CLOG = sph("clog", .3, (C, 0, -3), GREEN, seg=16, scale=(1, 1.4, 1.2))
# safety valve (x=6)
V6 = C + 6.0
for sx in (-1, 1):
    box(f"hwL{sx}", (.09, 2.0, .35), (V6 + sx * .34, 0, -.12), SEC, .006); box(f"hwU{sx}", (.09, 2.0, .38), (V6 + sx * .34, 0, .56), SEC, .006)
    box(f"seat{sx}", (.12, 2.0, .06), (V6 + sx * .26, 0, -.17), SECD, .004)
box("vcap", (.95, 2.0, .12), (V6, 0, .81), SEC, .01)
PLUG = empty("PLUG", (V6, 0, -.05)); box("plugB", (.5, 1.2, .2), (0, 0, 0), RED, .02, parent=PLUG); cyl("plugS", .08, .2, (0, 0, .15), STEEL, parent=PLUG)
SPR = [tor(f"sp{i}", .22, .028, (V6, 0, 0), STEEL, rot=(math.radians(90), 0, 0)) for i in range(8)]
# gasket + rim (x=12)
G = C + 12.0
box("body", (.32, 2.0, 3.0), (G - .1, 0, -1.9), SEC, .01); box("flange", (.95, 2.0, .16), (G + .15, 0, -.5 + .05), SEC, .01)
box("skirt", (.14, 2.0, .45), (G + .22, 0, -.57), SEC, .008)
GASK = sph("gasket", .105, (G - .02, 0, -.4), RUBBER, seg=20, scale=(1, 9, 1))
HL = [tor(f"hl{i}", .8, .035, (C + i * 6.0 + (.2 if i == 2 else 0), 0, .15 if i < 2 else -.35), mat(f"hlm{i}", (1, .85, .3), 0, .5, emit=(1, .8, .2), es=0), rot=(math.radians(90), 0, 0)) for i in range(3)]
LC_KEY = light("keyC", 'AREA', (C - 2, -9, 5), 5000, (.9, .95, 1), 5, rot=(math.radians(75), 0, math.radians(-15)))
LC_RIM = light("rimC", 'AREA', (C + 3, -6, -6), 1800, (.4, .7, 1), 5, rot=(math.radians(100), 0, math.radians(10)))
LC_P = light("presC", 'POINT', (C, -.5, -1.4), 0, (.3, .8, 1), .6)
SC = [sph(f"sc{i}", .055, (0, 0, -300), PRES, seg=8) for i in range(90)]
SCV = [(BR.random(), BR.random(), BR.random(), BR.uniform(.4, 1.1), BR.uniform(0, 6.28)) for _ in SC]
JT = [sph(f"jt{i}", .06, (0, 0, -300), JETM, seg=8) for i in range(96)]
# ================= WORLD P: 1679 Papin steam digester =================
P = OXP
box("ptable", (14, 8, .3), (P, 0, -.15), WOOD, 0); box("pwall", (40, .3, 14), (P, 5, 5), mat("pw", (.1, .06, .035), 0, .9), 0)
PPOT = empty("PPOT", (P, 0, 0)); cyl("ppot", .95, 1.3, (0, 0, .65), IRON, v=64, parent=PPOT); tor("pr1", .96, .06, (0, 0, 1.28), IRONL, parent=PPOT); tor("pr2", .96, .05, (0, 0, .08), IRONL, parent=PPOT)
for i in range(18):
    a = i / 18 * 2 * math.pi; sph(f"riv{i}", .035, (math.cos(a) * .96, math.sin(a) * .96, .35), IRONL, parent=PPOT, seg=6)
    sph(f"riv2{i}", .035, (math.cos(a) * .96, math.sin(a) * .96, 1.0), IRONL, parent=PPOT, seg=6)
cyl("plid", .98, .16, (0, 0, 1.38), IRONL, v=64, parent=PPOT)
for sx in (-1, 1): box(f"ypost{sx}", (.16, .16, .8), (sx * .9, 0, 1.85), IRONL, .02, parent=PPOT)
box("ybar", (2.1, .22, .16), (0, 0, 2.28), IRONL, .02, parent=PPOT); cyl("yscrew", .09, .9, (0, 0, 1.85), IRON, v=16, parent=PPOT); cyl("yknob", .24, .08, (0, 0, 2.5), IRONL, v=6, parent=PPOT)
cyl("pvalve", .07, .22, (.55, .0, 1.55), IRONL, v=16, parent=PPOT)
PLEV = empty("PLEV", (.0, -.15, 1.9), parent=PPOT)   # pivot post + lever (safety valve)
box("lpost", (.14, .14, .8), (-.35, -.15, 1.5), IRONL, .02, parent=PPOT)
PL = empty("PL", (-.35, -.15, 1.92), parent=PPOT); box("lever", (2.4, .1, .09), (1.2, 0, 0), IRONL, .01, parent=PL); cyl("lwt", .13, .26, (2.0, 0, -.18), IRON, v=24, parent=PL)
for i, x in enumerate((-2.2, 2.4)):
    cyl(f"cand{i}", .13, .8, (P + x, -1.4, .4), CAND, v=16); sph(f"cfl{i}", .09, (P + x, -1.4, .92), CFL, seg=10, scale=(1, 1, 1.6))
LP_K = light("keyP", 'POINT', (P - 2.2, -2.2, 2.0), 700, (1, .6, .25), .5); LP_K2 = light("keyP2", 'POINT', (P + 2.4, -2.2, 2.0), 500, (1, .6, .25), .5)
LP_R = light("rimP", 'AREA', (P + 1, 4, 5), 1200, (1, .55, .25), 3, rot=(math.radians(-60), 0, 0)); LP_F = light("fillP", 'AREA', (P, -6, 4), 700, (1, .75, .5), 4, rot=(math.radians(70), 0, 0))
SP = [sph(f"sp_{i}", .09, (0, 0, -300), STEAM, seg=14) for i in range(30)]
DU = [sph(f"du{i}", .02, (P + BR.uniform(-5, 5), BR.uniform(-3, 3), BR.uniform(.3, 4)), mat(f"du{i}", (1, .8, .5), 0, .5, emit=(1, .75, .4), es=25), seg=6) for i in range(34)]
# ---------------- world / camera ----------------
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.012, .014, .02, 1); bg.inputs[1].default_value = 1
bpy.ops.object.camera_add(); CAM = bpy.context.object; S.camera = CAM; CAM.data.sensor_width = 36
TGT = empty("tgt"); tc = CAM.constraints.new('TRACK_TO'); tc.target = TGT; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
CAM.data.dof.use_dof = True; CAM.data.dof.focus_object = TGT
# ================= per-frame state =================
VENT_W = Vector((0, .5, 1.15 + .62))            # weight position in cooker-local (lid-local z .62 + 1.15)
def heat_of(t):
    if t < B[1]: return .7
    if t < B[2]: return lerp(.35, 1.0, ease(k(t, B[1], B[1] + 6)))
    if t < B[3]: return 1.0
    return .8
def puff_state(t, t0, period):   # periodic whistle bursts; returns (weight lift, time since burst start or -1)
    if t < t0: return 0., -1., -1
    ph = (t - t0) % period
    lift = .11 * (ease(k(ph, 0, .06)) - ease(k(ph, .3, .42))); return max(0., lift), (ph if ph < .6 else -1.), int((t - t0) // period)
def steam_A(t, mode, heat, wstate=None):
    for i, s in enumerate(SA):
        r1, r2, r3, sp, ph = SAV[i]; p = None
        if mode == 'puff' and wstate:
            per = wstate[0]; t0 = wstate[1]; n = int(((t - t0) // per)) if t >= t0 else -1
            slot = i % 4; nn = n - slot
            if nn >= 0 and t >= t0:
                tb = t0 + nn * per; u = (t - tb) / 1.5
                if 0 <= u < 1:
                    p = Vector((VENT_W.x + (r1 - .5) * .35 * u + .5 * u * (r2 - .5), VENT_W.y + (r3 - .5) * .3 * u, VENT_W.z + .15 + u * (1.2 + r2 * 1.2) * sp)); sc = (.4 + 1.8 * u) * (1 - u * .85)
        elif mode == 'escape':
            L = 2.8 / sp; u = ((t * .5 + ph) % L) / L
            ang = ph * 5 + u * 3; rad = .8 * math.sqrt(r1)
            p = Vector((math.cos(ang) * rad * (1 - u * .4) + math.sin(t + ph) * .2 * u, math.sin(ang) * rad * (1 - u * .4) * .8 + .1, .65 + u * (3.6 + r2) )); sc = (.5 + 2.4 * u) * (1 - ei(u) * .8)
        elif mode == 'trapped':
            sp2 = (.5 + heat * 1.1) * sp * 1.4
            x = (tri(t * sp2 * .8 + ph) * 2 - 1) * .8; y = (tri(t * sp2 * .63 + ph * 2) * 2 - 1) * .7; z = lerp(WL + .08, 1.08, tri(t * sp2 * 1.0 + ph * 3))
            rr = math.hypot(x, y)
            if rr > .85: x *= .85 / rr; y *= .85 / rr
            p = Vector((x, y, z)); sc = .75 + .3 * r2
        if p is None: far(s); s.scale = (1, 1, 1)
        else: s.location = Vector((0, 0, .8)) + p; s.scale = (sc, sc, sc)
def bubbles(t, heat, on):
    for i, b in enumerate(BB):
        if not on: far(b); continue
        r1, r2, r3 = ((i * .6180339) % 1, (i * .3247) % 1, (i * .7548) % 1); L = 1.7 / (.4 + heat); u = ((t * (.6 + heat * .6) + r3 * 3) % L) / L
        ang = i * 2.4; rad = .15 + .7 * r1
        b.location = (math.cos(ang) * rad, math.sin(ang) * rad * .8 + .05, .8 + .15 + u * (WL - .17)); sc = .6 + r2 * .9; b.scale = (sc, sc, sc)
def state_A(t):
    # ---- flames / heat ----
    h = heat_of(t)
    for i, f in enumerate(FL):
        fl = .55 + .45 * h; hh = (.16 + .1 * math.sin(t * 17 + i * 1.7) * .5 + .14 * h * (1 + .4 * math.sin(t * 11 + i))) * fl
        f.scale = (1, 1, hh); a = i / 30 * 2 * math.pi; rr = .76 if i % 2 else .5; f.location = (math.cos(a) * rr, math.sin(a) * rr, .46 + hh / 2)
    LA_HEAT.data.energy = 650 * h
    # ---- lid ----
    lid_off = B[1] <= t < B[2]; fly = B[2] <= t < B[2] + 2.3
    if t < B[1] or t >= B[2] + 2.3:
        LID.location = (0, 0, 1.15); LID.rotation_euler = (0, 0, 0)
    elif lid_off:
        LID.location = (5.5 - ease(k(t, B[1], B[1] + .5)) * 0 , 0, 4.2); LID.rotation_euler = (math.radians(18), math.radians(-12), 0)
    else:
        u = k(t, B[2], B[2] + 1.5); v = k(t, B[2] + 1.5, B[2] + 2.3)
        x = 5.5 * (1 - ease(u)); z = lerp(4.2, 2.6, ease(u)) if v == 0 else lerp(2.6, 1.15, ei(v))
        LID.location = (x, 0, z); LID.rotation_euler = (math.radians(18) * (1 - ease(u)), math.radians(-12) * (1 - ease(u)), math.radians(-40) * (1 - ease(k(t, B[2] + 1.6, B[2] + 2.3))))
    # ---- weight / steam / bubbles ----
    wl_lift = 0.; mode = 'none'; ws = None
    if t < B[1]:
        per = .55; t0 = .12; lift, ph, n = puff_state(t, t0, per); wl_lift = lift; mode = 'puff'; ws = (per, t0)
    elif t >= B[6]:
        per = .8; t0 = B[6] + .1; lift, ph, n = puff_state(t, t0, per); wl_lift = lift; mode = 'puff'; ws = (per, t0)
    elif B[1] <= t < B[2]: mode = 'escape'
    elif B[2] + 2.3 <= t < B[3]: mode = 'trapped'
    WGT.location = (0, .5, .62 + wl_lift) if t < B[1] or t >= B[6] else (0, .5, .62)
    if t < B[1] or t >= B[6]: WGT.rotation_euler = (math.sin(t * 90) * .05 * (wl_lift > .01), 0, 0)
    steam_A(t, mode, h, ws)
    bubbles(t, h, B[1] <= t < B[3])
    trapped = B[2] + 2.3 <= t < B[3]; hot = ease(k(t, B[2] + 4.5, B[2] + 9.0)) if trapped else 0.
    setm(WATER, "Emission Color", (lerp(.04, .95, hot), lerp(.25, .35, hot), lerp(.9, .08, hot), 1)); setm(WATER, "Emission Strength", .55 + .8 * hot)
    LA_IN.data.energy = (160 + 380 * hot) if trapped else 0
def lifted_cycle(u, P0, per=2.1):   # periodic weight lift cycle; returns lift height and 'burst phase' (0..1 during venting, else -1)
    if u < P0: return 0., -1.
    ph = (u - P0) % per; lift = .3 * (ease(k(ph, .0, .1)) - ease(k(ph, .75, 1.0))); bp = k(ph, .0, .85) if ph < .85 else -1.
    return lift, bp
def roam(sites, t, i, speed, amp_x, z0, z1, press=1.):
    r1, r2, r3, sp, ph = SCV[i]; cx = sites[i % len(sites)]
    f = speed * sp * (.6 + press * .8)
    return Vector((cx + (tri(t * f * .9 + ph) * 2 - 1) * amp_x, (tri(t * f * .7 + ph * 2) * 2 - 1) * .85, lerp(z0, z1, tri(t * f * 1.1 + ph * 3))))
def jets(t, origin_dirs, t0, dur, pool, speed=3.2, spread=.5, grav=0.):
    on = t0 <= t < t0 + dur; n = len(pool)
    for j, s in enumerate(pool):
        if not on: far(s); continue
        o, d = origin_dirs[j % len(origin_dirs)]; r = (j * .7548 + .13) % 1; r2 = (j * .5698 + .31) % 1
        u = ((t - t0) * 1.0 - r * .5) % .7
        if (t - t0) < r * .5: far(s); continue
        dv = Vector(d).normalized(); pp = Vector(o) + dv * speed * u + Vector((0, (r2 - .5) * 1.4, (r - .5) * spread * u * 3)) - Vector((0, 0, grav * u * u))
        s.location = pp; sc = .7 + 1.8 * u; s.scale = (sc, sc, sc)
def state_C(t):
    LC_P.data.energy = 0; plug_z = -.05; plug_up = 0.
    for s in JT: far(s)
    if B[3] <= t < B[4]:
        u = t - B[3]; lift, bp = lifted_cycle(u, 3.1); sites = [C]
        press = .6 + .5 * k(u, 0, 3.1) if lift == 0 else .4
        VWT.location = (C, 0, lift); setm_wg = lift > .01
        for i, s in enumerate(SC):
            if i >= 70: far(s); continue
            p = roam(sites, t, i, .9, 1.5, -2.3, -.45, press);
            if lift > .01 or bp > 0:   # pressure funnels into the vent while it vents
                pass
            s.location = Vector(p) + Vector((0, 0, 0)); s.scale = (1, 1, 1)
        LC_P.data.energy = 900 * (.4 + .6 * k(u, 0, 3.1)) + 600 * (lift > .01); LC_P.location = (C, -.5, -1.2)
        wg = bpy.data.materials["wg"].node_tree.nodes["Principled BSDF"]; wg.inputs["Emission Strength"].default_value = 18 * k(lift, .02, .2)
        if u >= 3.1:
            ph = (u - 3.1) % 2.1; ev = int((u - 3.1) // 2.1); tb = B[3] + 3.1 + ev * 2.1 + .05
            jets(t, [((C - .55, -.9, .72), (-1, 0, .25)), ((C + .55, -.9, .72), (1, 0, .25))], tb, .85, JT[:60], 4.0, .6, 2.0)
        for hl in HL: hl.location.z = -300
        PLUG.location = (V6, 0, -.05); CLOG.location = (C, 0, -3)
        for i, sp in enumerate(SPR): sp.location = (V6, 0, -300)
        GASK.location = (G - .02, 0, -.4); GASK.scale = (1, 9, 1)
    else:
        u = t - B[4]
        # stage 1 clog (0-2.1): vent blocked, weight stuck, pressure builds at site 0
        clog = ease(k(u, .15, .9)); CLOG.location = (C, 0, lerp(-2.6, -.22, clog)); VWT.location = (C, 0, 0)
        if u > 2.3: CLOG.location = (C, 0, -.22)
        # stage 2 safety valve pops at 2.3
        pop = ease(k(u, 2.3, 2.38)) * (1 - ease(k(u, 4.0, 4.3))); plug_z = -.05 + .5 * pop; PLUG.location = (V6, 0, plug_z)
        ptop = plug_z + .25; cap_z = .75
        for i, sp in enumerate(SPR): sp.location = (V6, 0, lerp(ptop + .02, cap_z - .02, (i + .5) / 8))
        # stage 3 gasket (from 4.9)
        gb = ease(k(u, 4.9, 5.5)); GASK.location = (G - .02 + .6 * gb, 0, -.4 + .02 * gb); GASK.scale = (1 + .8 * gb, 9, 1 - .35 * gb)
        sites = [C, V6, G - .3]; pr = 1 + 1.2 * k(u, 0, 2.3)
        for i, s in enumerate(SC):
            site = i % 3; cx = sites[site]; bust = (site == 1 and 2.3 <= u < 4.2) or (site == 2 and 4.9 <= u < 7.7)
            p = roam(sites, t, i, 1.1, 1.3, -2.3, -.5, pr + (u > 4.9) * .4)
            if site == 1 and u >= 2.3 and u < 4.2: p.z = lerp(p.z, -.55, .35)
            s.location = p; s.scale = (1, 1, 1)
        LC_P.location = (C + (0 if u < 2.1 else (V6 - C if u < 4.5 else G - C)), -.5, -1.3); LC_P.data.energy = 900 + 1000 * k(u, 0, 2.3)
        # jets
        jets(t, [((V6, -.9, .1), (0, 0, 1)), ((V6 - .45, -.9, .4), (-1, 0, .6)), ((V6 + .45, -.9, .4), (1, 0, .6))], B[4] + 2.3, 1.9, JT[:36], 4.5, .5, 2.4)
        jets(t, [((G + .3, -.9, -.4), (1, 0, .12))], B[4] + 4.9, 2.8, JT[36:72], 4.2, .4, 1.0)
        # recap highlights
        gl = ease(k(u, 8.1, 8.5)); pul = .5 + .5 * math.sin(t * 7)
        for i, hl in enumerate(HL): hl.location = (C + i * 6.0 + (.2 if i == 2 else 0), -1.05, (.15 if i < 2 else -.35) if u >= 8.1 else -300)
        for i, hl in enumerate(HL): hl.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 18 * gl * (.5 + pul * .5) * (1 if u >= 8.1 else 0)
def state_P(t):
    u = t - B[5]
    for i, s in enumerate(SP):
        T0 = [1.0, 2.6, 4.2][i % 3]; n = i // 3; uu = (u - T0 - n * .05) / 1.4
        if 0 < uu < 1 and n < 10:
            s.location = (P + .55 + math.sin(i * 1.3) * .25 * uu, math.cos(i * 2.1) * .2 * uu, 1.7 + uu * 1.6 + n * .03); sc = (.5 + 1.8 * uu) * (1 - uu * .8); s.scale = (sc, sc, sc)
        else: far(s)
    lv = sum(.12 * (ease(k(u, T, T + .1)) - ease(k(u, T + .55, T + .9))) for T in (1.0, 2.6, 4.2))
    PL.rotation_euler = (0, math.radians(-3) - lv, 0)
    for i, d in enumerate(DU): d.location = (P + math.sin(t * .3 + i) * 5, math.cos(t * .21 + i * 1.7) * 3, 1 + ((t * .12 + i * .37) % 1) * 3.5)
    LP_K.data.energy = 700 + 80 * math.sin(t * 13); LP_K2.data.energy = 500 + 70 * math.sin(t * 11 + 2)
def cam_put(p, look, lens, fstop=4.0, shake=0.):
    t = cam_put.t
    if shake: p = p + Vector((math.sin(t * 37) * shake, math.cos(t * 29) * shake, math.sin(t * 43) * shake))
    CAM.location = p; TGT.location = look; CAM.data.lens = lens; CAM.data.dof.aperture_fstop = fstop
def camera(t):
    cam_put.t = t; V = lambda *a: Vector(a[0]) if len(a) == 1 else Vector(a)
    ce = V(0, 0, 1.7)
    if t < B[1]:       # HOOK: macro on whistle weight, then pull back
        u = ease(k(t, 2.0, 4.0)); m = V(0, .5, 2.57)
        cam_put(V((lerp(.8, 3.2, u), lerp(-1.7, -9.0, u), lerp(2.35, 2.9, u))), V(lerp(m.x, ce.x, u), lerp(m.y, ce.y, u), lerp(m.z, ce.z - .1, u)), lerp(80, 42, u), lerp(2.2, 5.6, u), .012 * (1 - u))
    elif t < B[2]:     # OPEN POT: wide, push in, then tilt up to follow the steam
        u = ease(k(t, B[1], B[1] + 4.2)); v = ease(k(t, B[1] + 6.0, B[2]))
        cam_put(V((lerp(.9, .5, u), lerp(-7.8, -5.6, u), lerp(2.2, 1.9, u))), V(0, 0, lerp(1.45, 1.5, u) + v * 1.9), 40, 5.6)
    elif t < B[3]:     # LOCK + TRAPPED: follow the lid in, then cut-away close, slow orbit
        u = k(t, B[2], B[2] + 2.3); w = ease(k(t, B[2] + 2.3, B[2] + 4.0)); o = k(t, B[2] + 4.0, B[3])
        cp = V(lerp(1.6, .5, w) + math.sin(o * 1.2) * .6 * w, lerp(-8.2, -3.8, w) - o * .6, lerp(3.1, 1.75, w)); cam_put(cp, V(lerp(1.5 * (1 - ease(u)), 0, w), 0, lerp(2.6 - 1.3 * u, 1.55, w)), 40, 4.5)
    elif t < B[4]:     # LID SECTION: weight on the vent
        u = ease(k(t, B[3], B[4])); cam_put(V(C + lerp(.8, .2, u), lerp(-16, -10.5, u), lerp(.5, .25, u)), V(C, 0, lerp(-.5, -.35, u)), 55, 8)
    elif t < B[5]:     # THREE SAFETY LAYERS: pan between the features, pull back at the end
        u = t - B[4]; xs = C + 0 + 6 * ease(k(u, 1.7, 2.2)) + 6 * ease(k(u, 3.9, 4.5)); back = ease(k(u, 7.7, 8.6)); xs = lerp(xs, C + 6, back)
        cam_put(V(xs, lerp(-10, -22, back), lerp(-.25, -.2, back)), V(xs, 0, lerp(-.3, -.35, back)), lerp(52, 30, back), 9)
    elif t < B[6]:     # 1679: slow orbit around Papin's digester
        u = ease(k(t, B[5], B[6])); a = lerp(-.55, .5, u); cam_put(V(P + math.sin(a) * 6.2, -math.cos(a) * 6.2, lerp(2.0, 2.7, u)), V(P + .35, 0, lerp(1.35, 1.6, u)), 45, 3.2)
    else:              # CTA: pull back from the whistling cooker
        u = ease(k(t, B[6], B[7])); cam_put(V(lerp(1.4, 2.6, u), lerp(-5.5, -10.5, u), lerp(1.9, 2.8, u)), V(0, 0, lerp(1.6, 1.7, u)), lerp(40, 36, u), 5.2)
for f in range(FS, FE + 1):
    t = (f - 1) / FPS; S.frame_set(f)
    inA = t < B[3] or t >= B[6]; inC = B[3] <= t < B[5]; inP = B[5] <= t < B[6]
    if inA: state_A(t)
    if inC: state_C(t)
    if inP: state_P(t)
    camera(t)
    for l in (LA_KEY, LA_RIM, LA_FILL, LA_HEAT, LA_IN, LA_TOP): l.hide_render = not inA
    for l in (LC_KEY, LC_RIM, LC_P): l.hide_render = not inC
    for l in (LP_K, LP_K2, LP_R, LP_F): l.hide_render = not inP
    bg.inputs[0].default_value = (.012, .014, .02, 1) if not inP else (.02, .012, .008, 1)
    S.render.filepath = f"{OUT}/f_{f:04d}"; bpy.ops.render.render(write_still=True); print("rendered", f, flush=True)
