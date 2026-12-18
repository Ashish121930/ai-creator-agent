import bpy, bmesh, math, sys, os, time
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]
S0, S1, OUT, SPP, W, H = int(A[0]), int(A[1]), A[2], int(A[3]), int(A[4]), int(A[5])
STEP = int(A[6]) if len(A) > 6 else 1
HERE = os.path.dirname(os.path.abspath(__file__)); T = HERE + '/tex/'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = W; sc.render.resolution_y = H
sc.eevee.taa_render_samples = SPP
try:
    sc.eevee.volumetric_tile_size = '8'
except Exception as e: print('tile',e)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
N = 144  # 6 s at 24 fps


def mat(name, col, rough=0.5, metal=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    return m


def box(name, loc, sz, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = name
    o.scale = (sz[0] / 2, sz[1] / 2, sz[2] / 2); o.data.materials.append(m); return o


def tmat(name, base, scale, tint=(1, 1, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    gp = nt.nodes.new('ShaderNodeNewGeometry'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
    nt.links.new(gp.outputs['Position'], mp.inputs['Vector'])
    def img(suffix, cs):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(T + base + suffix + '_1k.jpg'); n.image.colorspace_settings.name = cs
        n.projection = 'BOX'; n.projection_blend = 0.2; nt.links.new(mp.outputs['Vector'], n.inputs['Vector']); return n
    d = img('_diff', 'sRGB'); a = img('_arm', 'Non-Color'); nr = img('_nor_gl', 'Non-Color')
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1; mix.inputs[7].default_value = (*tint, 1)
    nt.links.new(d.outputs['Color'], mix.inputs[6]); nt.links.new(mix.outputs[2], bs.inputs['Base Color'])
    sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(a.outputs['Color'], sp.inputs['Color'])
    nt.links.new(sp.outputs['Green'], bs.inputs['Roughness']); nt.links.new(sp.outputs['Blue'], bs.inputs['Metallic'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(nr.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], bs.inputs['Normal'])
    return m


def glow_mat(name, col, strength, facing_pow=2.5):
    """transparent shell: bright at grazing angles, clear when facing camera"""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.surface_render_method = 'BLENDED'
    nt = m.node_tree; nt.nodes.clear()
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    inv0 = nt.nodes.new('ShaderNodeMath'); inv0.operation = 'SUBTRACT'; inv0.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs['Facing'], inv0.inputs[1])
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'POWER'; inv.inputs[1].default_value = facing_pow
    nt.links.new(inv0.outputs[0], inv.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1); em.inputs['Strength'].default_value = strength
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(inv.outputs[0], mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs['Surface'])
    return m, em.inputs['Strength']


w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.003, 0.004, 0.008, 1)

# ---------- lab ----------
floor = box('floor', (0, 0, -0.3), (60, 40, 0.6), tmat('floor', 'square_tiles', 0.5, (0.16, 0.2, 0.28)))
TL, TD, TH = 15.0, 6.6, 5.2       # tank length x, depth y, height z
Z0 = 1.1                          # tank floor height (on a table)
steel = mat('steel', (0.55, 0.58, 0.62), 0.3, 1)
dark = mat('dark', (0.04, 0.045, 0.055), 0.5, 0.4)
box('table', (0, 0, Z0 / 2 - 0.05), (TL + 1.6, TD + 1.6, Z0 - 0.1), dark)
# frame beams
for sx in (-1, 1):
    for sy in (-1, 1):
        box('post', (sx * (TL / 2 + 0.1), sy * (TD / 2 + 0.1), Z0 + TH / 2), (0.22, 0.22, TH + 0.2), steel)
for sy in (-1, 1):
    box('beamx', (0, sy * (TD / 2 + 0.1), Z0 + TH + 0.05), (TL + 0.4, 0.22, 0.22), steel)
    box('beamx2', (0, sy * (TD / 2 + 0.1), Z0 - 0.05), (TL + 0.4, 0.22, 0.22), steel)
for sx in (-1, 1):
    box('beamy', (sx * (TL / 2 + 0.1), 0, Z0 + TH + 0.05), (0.22, TD + 0.4, 0.22), steel)
    box('beamy2', (sx * (TL / 2 + 0.1), 0, Z0 - 0.05), (0.22, TD + 0.4, 0.22), steel)
# glass front/back
gl = bpy.data.materials.new('glass'); gl.use_nodes = True; gl.surface_render_method = 'BLENDED'
gn = gl.node_tree; gn.nodes.clear()
tr = gn.nodes.new('ShaderNodeBsdfTransparent'); gg = gn.nodes.new('ShaderNodeBsdfGlossy'); gg.inputs['Roughness'].default_value = 0.03
mx = gn.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.06
oo = gn.nodes.new('ShaderNodeOutputMaterial')
gn.links.new(tr.outputs[0], mx.inputs[1]); gn.links.new(gg.outputs[0], mx.inputs[2]); gn.links.new(mx.outputs[0], oo.inputs['Surface'])
for sy in (-1, 1):
    box('glass', (0, sy * TD / 2, Z0 + TH / 2), (TL, 0.04, TH), gl)
# water volume
wm = bpy.data.materials.new('water'); wm.use_nodes = True; wn = wm.node_tree; wn.nodes.clear()
vs = wn.nodes.new('ShaderNodeVolumePrincipled'); vs.inputs['Color'].default_value = (0.35, 0.65, 1, 1); vs.inputs['Density'].default_value = 0.035; vs.inputs['Anisotropy'].default_value = 0.4
wo = wn.nodes.new('ShaderNodeOutputMaterial'); wn.links.new(vs.outputs['Volume'], wo.inputs['Volume'])
box('water', (0, 0, Z0 + TH / 2 - 0.1), (TL - 0.1, TD - 0.1, TH - 0.4), wm)

# ---------- particle + shells ----------
c_ratio = 0.755                       # light speed in water / particle speed
X0, X1 = -6.4, 6.4
ZP = Z0 + TH / 2 - 0.2
def ppos(f):
    u = (f - 1) / (N - 1); return Vector((X0 + (X1 - X0) * u, 0.0, ZP))
vp = (X1 - X0) / (N - 1)              # units per frame

pm, pstr = glow_mat('part', (0.75, 0.9, 1.0), 20, 0.8)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, segments=32, ring_count=16); part = bpy.context.object
pe = bpy.data.materials.new('pcore'); pe.use_nodes = True; pn = pe.node_tree; pn.nodes.clear()
em = pn.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.85, 0.95, 1, 1); em.inputs['Strength'].default_value = 18
po = pn.nodes.new('ShaderNodeOutputMaterial'); pn.links.new(em.outputs[0], po.inputs['Surface']); part.data.materials.append(pe)
bpy.ops.object.light_add(type='POINT', location=(0, 0, ZP)); pl = bpy.context.object; pl.data.energy = 1800; pl.data.use_shadow = False; pl.data.color = (0.4, 0.7, 1); pl.data.shadow_soft_size = 0.3

# envelope cone (shock cone), half-angle 49 deg, apex at particle, opens backward
LC = 2.6; RC = LC * math.tan(math.radians(49))
bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=RC, radius2=0.0, depth=LC); cone = bpy.context.object
def opencone(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES')
    bm.to_mesh(o.data); bm.free()
opencone(cone)
cone.rotation_euler = (0, math.radians(90), 0)
cm, cstr = glow_mat('cone', (0.2, 0.55, 1.0), 2.0, 4.0); cone.data.materials.append(cm)
cm2, cstr2 = glow_mat('cone2', (0.3, 0.65, 1.0), 0.6, 4.0)
bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=RC * 1.06, radius2=0.0, depth=LC * 1.06); cone_o = bpy.context.object
opencone(cone_o); cone_o.rotation_euler = (0, math.radians(90), 0); cone_o.data.materials.append(cm2)

# expanding wavelets (Huygens spheres)
EMIT = 9      # frames between emissions
shells = []
for k in range(0, N + 1, EMIT):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=48, ring_count=24); s = bpy.context.object
    m, st = glow_mat('sh%d' % k, (0.25, 0.6, 1.0), 1.5, 5.0); s.data.materials.append(m)
    shells.append((k + 1, s, st))

# photon rays: thin streaks at 41 deg from the +x axis (forward), from the trail
rays = []
RAYN = 7
rm, rstr = glow_mat('ray', (0.45, 0.75, 1.0), 4.0, 0.5)
for k in range(0, N + 1, 6):
    for j in range(RAYN):
        phi = 2 * math.pi * j / RAYN + k * 0.37
        d = Vector((math.cos(math.radians(41)), math.sin(math.radians(41)) * math.cos(phi), math.sin(math.radians(41)) * math.sin(phi)))
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.008, depth=1.0); r = bpy.context.object; r.data.materials.append(rm)
        rays.append((k + 1, d, r))

# ---------- lights ----------
def light(kind, loc, e, col, size=1, rot=None):
    bpy.ops.object.light_add(type=kind, location=loc); l = bpy.context.object; l.data.energy = e; l.data.color = col
    if kind == 'AREA': l.data.size = size
    if rot: l.rotation_euler = rot
    return l
light('AREA', (0, -14, 9), 1800, (0.5, 0.65, 1.0), 10, (math.radians(62), 0, 0))
light('AREA', (0, 14, 9), 900, (0.4, 0.55, 0.9), 10, (math.radians(-62), 0, 0))
light('AREA', (0, 0, 12), 900, (0.5, 0.6, 0.9), 14)

# ---------- camera ----------
bpy.ops.object.camera_add(location=(0, -12, 4)); cam = bpy.context.object; cam.data.lens = 30; sc.camera = cam
bpy.ops.object.empty_add(location=(0, 0, ZP)); tgt = bpy.context.object
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'


def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def setup(f):
    p = ppos(f)
    part.location = p; pl.location = p
    # cone: apex at particle, base behind
    cone.location = p - Vector((LC / 2, 0, 0)); cone_o.location = p - Vector((LC * 1.06 / 2, 0, 0))
    appear = ease((f - 2) / 14.0)
    cstr.default_value = 2.5 * appear; cstr2.default_value = 0.8 * appear
    cone.scale = (appear, appear, appear if False else 1); cone_o.scale = (appear, appear, 1)
    cone.hide_render = appear <= 0.01; cone_o.hide_render = appear <= 0.01
    # wavelets
    for (f0, s, st) in shells:
        age = f - f0
        if age < 0:
            s.hide_render = True; continue
        s.hide_render = False
        r = max(0.001, c_ratio * vp * age)
        s.location = ppos(f0); s.scale = (r, r, r)
        st.default_value = 1.8 * max(0.0, 1 - age / 60.0)
        if st.default_value < 0.02: s.hide_render = True
    # rays
    for (f0, d, r) in rays:
        age = f - f0
        if age < 0 or age > 40:
            r.hide_render = True; continue
        r.hide_render = False
        L = 0.07 * age
        o = ppos(f0)
        r.location = o + d * (L / 2)
        r.rotation_mode = 'QUATERNION'
        r.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
        r.scale = (1, 1, max(L, 0.001))
    # camera orbit around particle
    u = (f - 1) / (N - 1)
    az = math.radians(-100 + 95 * ease(u))   # from side to rear-left
    el = math.radians(8 + 8 * ease(u))
    rad = 19.0 - 3.0 * ease(u)
    c = p + Vector((0.8, 0, 0))
    cam.location = (c.x + rad * math.cos(az) * math.cos(el) * -1 * -1 * 1, c.y + rad * math.sin(az) * math.cos(el), ZP + rad * math.sin(el) * 0.6)
    cam.location.x = c.x + rad * math.cos(az) * math.cos(el) - 1.5
    tgt.location = (p.x + 0.6, 0, ZP)


sc.frame_start = 1; sc.frame_end = N
sc.render.image_settings.file_format = 'PNG'
os.makedirs(OUT, exist_ok=True)
for fr in range(S0, min(S1, N) + 1, STEP):
    setup(fr); sc.frame_set(fr); sc.render.filepath = f'{OUT}/f_{fr:04d}.png'
    t = time.time(); bpy.ops.render.render(write_still=True); print('rendered', fr, round(time.time() - t, 1), 's', flush=True)
