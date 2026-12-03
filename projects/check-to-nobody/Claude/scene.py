# Blender stage, part 1: render setup, toon materials, ink outlines, geometry helpers.
# The 3D world is built from simple shapes in three.js Y-up coordinates (under ROOT) so the camera plan from the browser
# drops straight in. Characters stay 2D cards; everything else is real 3D.
# Run (after build.py):  blender -b -P scene.py -- --data data --out frames --frames 0-449 [--engine EEVEE|CYCLES|WORKBENCH] [--scale 1.0] [--samples 16] [--resume]
#              demo:     blender -b -P scene.py -- --demo --out demo        (no browser export needed: renders 3 stills of the example set)
import bpy, bmesh, json, math, os, sys, random
from mathutils import Vector, Quaternion, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d):
    return argv[argv.index(k) + 1] if k in argv else d
DATA = os.path.abspath(arg('--data', 'out')); OUT = os.path.abspath(arg('--out', 'frames'))
ENGINE = arg('--engine', 'EEVEE'); SCALE = float(arg('--scale', '1')); SAMPLES = int(arg('--samples', '16'))
spec = arg('--frames', '0-449'); FR = []
for part in spec.split(','):
    if '-' in part: a, b = map(int, part.split('-')); FR += list(range(a, b + 1))
    else: FR.append(int(part))
RESUME = '--resume' in argv
INKX = float(arg('--ink', '2.6'))
os.makedirs(OUT, exist_ok=True)
DEMO = '--demo' in argv
FRAMES = [] if DEMO else json.load(open(os.path.join(DATA, 'frames.json')))
ASPECT = arg('--aspect', '9:16')   # 9:16 Shorts or 16:9 longform

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.resolution_x, S.render.resolution_y = (int(1080 * SCALE), int(1920 * SCALE)) if ASPECT == '9:16' else (int(1920 * SCALE), int(1080 * SCALE))
S.render.fps = 30
S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; S.view_settings.exposure = 0.45
if ENGINE == 'WORKBENCH':   # fast motion proxy for the QA gate only
    S.render.engine = 'BLENDER_WORKBENCH'; S.display.shading.light = 'STUDIO'; S.display.shading.color_type = 'TEXTURE'
    S.display.render_aa = 'OFF'
elif ENGINE == 'CYCLES':
    S.render.engine = 'CYCLES'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True
    try:
        pref = bpy.context.preferences.addons['cycles'].preferences; pref.compute_device_type = 'CUDA'; pref.get_devices()
        for d in pref.devices: d.use = True
        S.cycles.device = 'GPU' if any(d.type != 'CPU' for d in pref.devices) else 'CPU'
    except Exception: S.cycles.device = 'CPU'
else:
    S.render.engine = 'BLENDER_EEVEE'
    ee = S.eevee
    for k, v in [('taa_render_samples', SAMPLES), ('use_shadows', True), ('use_raytracing', True), ('shadow_ray_count', 2), ('shadow_step_count', 6), ('use_gtao', True)]:
        try: setattr(ee, k, v)
        except Exception: pass
    try: ee.ray_tracing_options.resolution_scale = '2'
    except Exception: pass

def hexc(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (a,)   # sRGB -> linear

# ---------------- world light ----------------
W = bpy.data.worlds.new('W'); S.world = W; W.use_nodes = True
bg = W.node_tree.nodes['Background']; bg.inputs[0].default_value = hexc('#c9b8b0'); bg.inputs[1].default_value = 0.5

# ---------------- materials ----------------
MATS = {}
def mat_toon(col, rough=0.62, spec=0.18, emit=None, emit_s=0.0):
    key = ('t', col, rough, spec, emit, emit_s)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('m_' + col); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = rough
    try: b.inputs['Specular IOR Level'].default_value = spec
    except Exception: pass
    if emit: b.inputs['Emission Color'].default_value = hexc(emit); b.inputs['Emission Strength'].default_value = emit_s
    MATS[key] = m; return m
def mat_emit(col, s=3.0):
    key = ('e', col, s)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('e_' + col); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = hexc(col); e.inputs[1].default_value = s
    nt.links.new(e.outputs[0], o.inputs[0]); MATS[key] = m; return m
IMGS = {}
def img(path):
    if path not in IMGS: IMGS[path] = bpy.data.images.load(path, check_existing=True)
    return IMGS[path]
def mat_tex(name, rep=(1, 1), alpha=False, unlit=False, rough=0.62):
    key = ('x', name, rep, alpha, unlit)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('x_' + name); m.use_nodes = True; nt = m.node_tree
    p = os.path.join(DATA, 'tex', name + '.png')
    if not os.path.exists(p): return mat_toon('#d9a32e' if name == 'coin' else '#8fbf6a' if name == 'bill' else '#e9e1d2')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(p)
    if rep != (1, 1):
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (rep[0], rep[1], 1)
        nt.links.new(tc.outputs['UV'], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0])
    b = nt.nodes['Principled BSDF']; nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if unlit: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.12
    if alpha:
        nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
        try: m.surface_render_method = 'DITHERED'
        except Exception: pass
    MATS[key] = m; return m
def mat_fade(col, emit=False):
    m = bpy.data.materials.new('f_' + col); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = 0.8
    if emit: b.inputs['Emission Color'].default_value = hexc(col); b.inputs['Emission Strength'].default_value = 1.2
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m
def set_alpha(m, a): m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = max(0.0, min(1.0, a))
# ink outline (inverted hull): dark where the hull faces away from us, invisible where it faces us
INK = bpy.data.materials.new('ink'); INK.use_nodes = True; nt = INK.node_tree; nt.nodes.clear()
_o = nt.nodes.new('ShaderNodeOutputMaterial'); _e = nt.nodes.new('ShaderNodeEmission'); _e.inputs[0].default_value = hexc('#1c1410'); _e.inputs[1].default_value = 1.0
_t = nt.nodes.new('ShaderNodeBsdfTransparent'); _g = nt.nodes.new('ShaderNodeNewGeometry'); _mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(_g.outputs['Backfacing'], _mx.inputs[0]); nt.links.new(_e.outputs[0], _mx.inputs[1]); nt.links.new(_t.outputs[0], _mx.inputs[2]); nt.links.new(_mx.outputs[0], _o.inputs[0])
try: INK.surface_render_method = 'DITHERED'
except Exception: pass
INK.use_backface_culling = False
try: INK.use_backface_culling_shadow = True
except Exception: pass

# ---------------- geometry (built in three.js Y-up coordinates under a root rotated +90 deg on X) ----------------
ROOT = bpy.data.objects.new('ROOT', None); S.collection.objects.link(ROOT); ROOT.rotation_euler = (math.pi / 2, 0, 0)
def grp(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); S.collection.objects.link(e); e.parent = parent or ROOT; e.rotation_mode = 'ZYX'; e.location = loc; e.rotation_euler = rot; return e
def bm_rotx(bm, ang): bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, 'X'))
def g_box(w, h, d):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True); bmesh.ops.scale(bm, vec=(w, h, d), verts=bm.verts); return bm
def g_cyl(rt, rb, h, seg=20, caps=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=rb, radius2=rt, depth=h, calc_uvs=True); bm_rotx(bm, -math.pi / 2); return bm
def g_sphere(r, u=16, v=10):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r, calc_uvs=True); return bm
def g_plane(w, h):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
    for l, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): l[uv].uv = c
    return bm
def g_circle(r, seg=48):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); c = bm.verts.new((0, 0, 0)); ring = [bm.verts.new((math.cos(a) * r, math.sin(a) * r, 0)) for a in [i / seg * 2 * math.pi for i in range(seg)]]
    for i in range(seg):
        f = bm.faces.new([c, ring[i], ring[(i + 1) % seg]])
        for l in f.loops: x, y, _ = l.vert.co; l[uv].uv = (0.5 + x / (2 * r), 0.5 + y / (2 * r))
    return bm
def g_ring(ri, ro, seg=32):
    bm = bmesh.new(); A = [bm.verts.new((math.cos(i / seg * 2 * math.pi) * ri, math.sin(i / seg * 2 * math.pi) * ri, 0)) for i in range(seg)]
    B = [bm.verts.new((math.cos(i / seg * 2 * math.pi) * ro, math.sin(i / seg * 2 * math.pi) * ro, 0)) for i in range(seg)]
    for i in range(seg): bm.faces.new([A[i], B[i], B[(i + 1) % seg], A[(i + 1) % seg]])
    return bm
def g_torus(R, r, tseg=32, rseg=8, arc=2 * math.pi):
    bm = bmesh.new(); closed = arc >= 2 * math.pi - 1e-6; n = tseg if closed else tseg + 1; rows = []
    for i in range(n):
        a = i / tseg * arc; row = []
        for j in range(rseg):
            b = j / rseg * 2 * math.pi; row.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        rows.append(row)
    for i in range(tseg if closed else tseg):
        A, B = rows[i], rows[(i + 1) % n]
        for j in range(rseg): bm.faces.new([A[j], B[j], B[(j + 1) % rseg], A[(j + 1) % rseg]])
    return bm
def g_cone(r, h, seg=12, open_end=False):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=not open_end, cap_tris=True, segments=seg, radius1=r, radius2=0.0, depth=h); bm_rotx(bm, -math.pi / 2); return bm
def g_octa(r):
    bm = bmesh.new(); P = [(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)]; v = [bm.verts.new(p) for p in P]
    for a, b, c in [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]: bm.faces.new([v[a], v[b], v[c]])
    return bm
def g_tube(pts, r, seg=8):
    bm = bmesh.new(); rings = []
    for i, p in enumerate(pts):
        p = Vector(p); d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0)); n1 = d.cross(up).normalized(); n2 = d.cross(n1)
        rings.append([bm.verts.new(p + (n1 * math.cos(j / seg * 6.283) + n2 * math.sin(j / seg * 6.283)) * r) for j in range(seg)])
    for i in range(len(rings) - 1):
        for j in range(seg): bm.faces.new([rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % seg], rings[i][(j + 1) % seg]])
    return bm
MESHES = {}
def obj(name, bm, mats, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, ink=0.012, share=None, smooth=False, shadow=True):
    if share and share in MESHES: me = MESHES[share]
    else:
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        if smooth:
            for p in me.polygons: p.use_smooth = True
        for m in (mats if isinstance(mats, list) else [mats]): me.materials.append(m)
        if ink: me.materials.append(INK)
        if share: MESHES[share] = me
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.parent = parent or ROOT; o.rotation_mode = 'ZYX'; o.location = loc; o.rotation_euler = rot
    if ink:
        md = o.modifiers.new('ink', 'SOLIDIFY'); md.thickness = ink * INKX; md.offset = 1.0; md.use_flip_normals = True; md.use_rim = False
        md.material_offset = len(me.materials) - 1
    if not shadow:
        try: o.visible_shadow = False
        except Exception: pass
    return o
def mesh_from(bm, name='tmp'): return bm
R = random.Random(11).random
P2 = math.pi / 2


# Blender stage, part 2: reusable props (rooms, lamps, desks, shelves, books, rounded boxes, a cartoon car).
DARKW = mat_toon('#2a1d16')
def sign_mat(name, lines, bg, fg, w=1024, h=320, border='#f0c75a'):
    # signs are generated by the exporter (tex/<name>.png); fall back to a solid colour
    p = os.path.join(DATA, 'tex', name + '.png')
    return mat_tex(name, unlit=True) if os.path.exists(p) else mat_toon(bg)
def room(parent, w, d, h, wallmat, floormat, ceilcol='#3a2a2a', ink_trim='#e0b04a'):
    obj('fl', g_plane(w, d), floormat, (0, 0, 0), (-P2, 0, 0), parent, ink=0)
    obj('wb', g_plane(w, h), wallmat, (0, h / 2, -d / 2), (0, 0, 0), parent, ink=0)
    obj('wl', g_plane(d, h), wallmat, (-w / 2, h / 2, 0), (0, P2, 0), parent, ink=0)
    obj('wr', g_plane(d, h), wallmat, (w / 2, h / 2, 0), (0, -P2, 0), parent, ink=0)
    obj('NOCEIL', g_plane(w, d), mat_toon(ceilcol), (0, h, 0), (P2, 0, 0), parent, ink=0)
    obj('bb', g_box(w, 0.18, 0.06), mat_toon(ink_trim), (0, 0.09, -d / 2 + 0.03), parent=parent, ink=0.006)
def lamp(parent, x, y, z, energy=80, col=(1.0, 0.88, 0.7), r=0.3):
    L = bpy.data.lights.new('pl', 'POINT'); L.energy = energy; L.color = col; L.shadow_soft_size = r
    lo = bpy.data.objects.new('pl', L); S.collection.objects.link(lo); lo.parent = parent; lo.location = (x, y, z); return lo
def desk(parent, x, z, col='#8a5a34', w=1.0, d=0.6, h=0.72):
    g = grp('desk', (x, 0, z), parent=parent); obj('top', g_box(w, 0.05, d), mat_toon(col), (0, h, 0), parent=g, ink=0.008)
    for sx in (-1, 1):
        for sz in (-1, 1): obj('leg', g_box(0.05, h, 0.05), mat_toon('#4a3020'), (sx * (w / 2 - 0.05), h / 2, sz * (d / 2 - 0.05)), parent=g, ink=0.004)
    return g
def books(parent, x, y, z, n=8, w=0.9):
    cols = ['#b8282b', '#2a4f9c', '#2fa35a', '#e0b04a', '#8a3fd1', '#c98a3a', '#1f6f73']
    for i in range(n): hgt = 0.22 + (i * 37 % 9) / 60; obj('bk', g_box(w / n * 0.9, hgt, 0.18), mat_toon(cols[i % len(cols)]), (x - w / 2 + (i + 0.5) * w / n, y + hgt / 2, z), parent=parent, ink=0.004)
def shelf(parent, x, z, ry=0.0, rows=4, w=1.4):
    g = grp('shelf', (x, 0, z), (0, ry, 0), parent); obj('frame', g_box(w, 2.2, 0.32), mat_toon('#5a3420'), (0, 1.1, -0.04), parent=g, ink=0.01)
    for r in range(rows): obj('board', g_box(w - 0.08, 0.04, 0.3), mat_toon('#8a5a34'), (0, 0.3 + r * 0.5, 0.0), parent=g, ink=0); books(g, 0, 0.32 + r * 0.5, 0.02, 7 + r, w - 0.2)
    return g

# ---- rounded / tapered boxes for the car and props ----
def g_rbox(w, h, d, r=0.05, seg=3, top_x=1.0, top_z=1.0, top_dz=0.0):
    bm = g_box(w, h, d)
    for v in bm.verts:
        if v.co.y > 0: v.co.x *= top_x; v.co.z = v.co.z * top_z + top_dz
    if r > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
    return bm
def tire(parent, loc, R_=0.34, white=True):
    w = grp('wheel', loc, parent=parent)
    obj('tyre', g_torus(R_ - 0.1, 0.11, 28, 10), mat_toon('#1a1418', 0.8), (0, 0, 0), (0, P2, 0), w, ink=0.008, smooth=True)
    if white: obj('ww', g_torus(R_ - 0.13, 0.035, 28, 6), mat_toon('#f6f3ee'), (0.075, 0, 0), (0, P2, 0), w, ink=0)
    obj('hub', g_cyl(R_ - 0.17, R_ - 0.17, 0.16, 20), mat_toon('#e8edf2', 0.15, 0.95), (0, 0, 0), (0, 0, P2), w, ink=0.004)
    obj('hubs', g_box(0.18, 0.04, 0.03), mat_toon('#d8282f'), (0.085, 0, 0), parent=w, ink=0)   # makes the spin visible
    return w
def make_car(parent, body='#3fc1c9', roof='#f6efe0', loc=(0, 0, 0), ry=0.0):
    car = grp('car', loc, (0, ry, 0), parent)
    B_ = mat_toon(body, 0.28, 0.55); RF = mat_toon(roof, 0.3, 0.4); CH = mat_toon('#eef3f8', 0.12, 0.95); GL = mat_toon('#9fd6f5', 0.08, 0.6, '#9fd6f5', 0.25)
    obj('body', g_rbox(1.9, 0.55, 4.7, 0.16, 4), B_, (0, 0.6, 0), parent=car, ink=0.016)
    obj('belt', g_rbox(1.94, 0.06, 4.5, 0.02, 2), CH, (0, 0.74, 0), parent=car, ink=0)
    obj('cabin', g_rbox(1.66, 0.5, 2.2, 0.08, 3, 0.9, 0.72), GL, (0, 1.1, -0.25), parent=car, ink=0.012)
    obj('roof', g_rbox(1.56, 0.08, 1.72, 0.04, 2), RF, (0, 1.37, -0.25), parent=car, ink=0.01)
    for sx in (-1, 1):
        obj('pillar', g_box(0.06, 0.48, 0.1), RF, (sx * 0.74, 1.1, -0.27), (0.0, 0, 0), car, ink=0.004)
        obj('fin', g_rbox(0.16, 0.34, 1.2, 0.05, 2, 0.6, 0.6, -0.25), B_, (sx * 0.84, 0.92, -1.75), parent=car, ink=0.008)
        obj('tail', g_sphere(0.07, 10, 8), mat_emit('#ff3a3a', 4), (sx * 0.84, 0.95, -2.37), parent=car, ink=0.003)
        obj('hlr', g_torus(0.11, 0.025, 20, 6), CH, (sx * 0.66, 0.7, 2.36), parent=car, ink=0)
        obj('hl', g_sphere(0.1, 12, 10), mat_emit('#fff6c8', 3), (sx * 0.66, 0.7, 2.33), parent=car, ink=0.003)
        obj('stripe', g_box(0.02, 0.1, 2.6), CH, (sx * 0.96, 0.55, 0.2), parent=car, ink=0)
    for z in (2.42, -2.42): obj('bump', g_rbox(2.0, 0.16, 0.16, 0.06, 3), CH, (0, 0.4, z), parent=car, ink=0.006)
    obj('grille', g_box(1.1, 0.22, 0.04), mat_toon('#2a2a30'), (0, 0.58, 2.36), parent=car, ink=0.004)
    for i in range(5): obj('gbar', g_box(1.08, 0.025, 0.03), CH, (0, 0.5 + i * 0.04, 2.38), parent=car, ink=0)
    obj('orn', g_cone(0.04, 0.16, 8), CH, (0, 0.92, 2.15), (P2 * 0.9, 0, 0), car, ink=0.002)
    obj('ant', g_cyl(0.006, 0.006, 0.8, 4), CH, (0.8, 1.2, 1.2), (0.25, 0, 0), car, ink=0)
    wheels = [tire(car, (sx * 0.86, 0.34, z)) for sx in (-1, 1) for z in (1.45, -1.45)]
    return car, wheels


# Blender stage, part 3: 3D FX pool (coins, bills, smoke puffs, sweat drops, shock rings, sparks, a fly). Hidden until a shot uses them.
FXG = grp('FXG')
COINM = [mat_toon('#d9a32e', 0.3, 0.6), mat_tex('coin', rough=0.3)]
COINS = []
for i in range(64):
    o = obj('coin', g_cyl(0.065, 0.065, 0.014, 22), COINM, parent=FXG, ink=0.004, share='coin')
    COINS.append({'o': o, 'r': [R() for _ in range(5)]})
# put the $ texture on the coin caps only (faces whose normal points along the axis)
me = MESHES['coin']
for p in me.polygons: p.material_index = 1 if abs(p.normal.y) > 0.9 else 0
BILLS = [{'o': obj('bill', g_plane(0.2, 0.094), mat_tex('bill'), parent=FXG, ink=0, share='bill'), 'r': [R() for _ in range(4)]} for i in range(12)]
PUFFS = []
for i in range(26):
    m = mat_fade('#f1eadf'); o = obj('puff', g_sphere(1.0, 14, 10), m, parent=FXG, ink=0.0, smooth=True, shadow=False); PUFFS.append({'o': o, 'm': m, 'r': [R(), R(), R()]})
SMOKE, SLAMP, CRASHP = PUFFS[:6], PUFFS[6:14], PUFFS[14:26]
SW = mat_toon('#8fd4ff', 0.15, 0.7)
SWEAT = []
for i in range(2):
    g = grp('drop', parent=FXG); obj('dr', g_sphere(0.03, 12, 10), SW, parent=g, ink=0.004, smooth=True); obj('dc', g_cone(0.029, 0.06, 12), SW, (0, 0.04, 0), parent=g, ink=0.004); SWEAT.append(g)
RINGS = []
for i in range(4):
    m = mat_fade('#7af0ff', emit=True); RINGS.append({'o': obj('ring', g_torus(1.0, 0.06, 40, 8, math.pi * 0.9), m, parent=FXG, ink=0, shadow=False), 'm': m})
TAG = grp('TAG', parent=FXG)
obj('tagp', g_plane(0.3, 0.13), mat_tex('tag', alpha=True, unlit=True), (-0.15, 0, 0), parent=TAG, ink=0)
obj('tags', g_cyl(0.003, 0.003, 0.12, 4), DARKW, (0.02, 0.05, 0), (0, 0, 1.0), TAG, ink=0)
BANG = grp('BANG', parent=FXG); BM = mat_toon('#ffd84a', 0.4)
obj('bang1', g_cyl(0.07, 0.035, 0.32, 14), BM, (0, 0.2, 0), parent=BANG, ink=0.01); obj('bang2', g_sphere(0.05, 12, 10), BM, (0, -0.04, 0), parent=BANG, ink=0.01, smooth=True)
AMB = [{'o': obj('spark', g_octa(1.0), mat_emit('#fff6c8', 5), parent=FXG, ink=0, share='spark', shadow=False), 'p': ((R() - 0.5) * 5, 1.6 + R() * 3, -4 + R() * 5), 'k': R() * 6} for i in range(14)]
FLY = grp('FLY', parent=FXG); obj('flyb', g_sphere(0.018, 10, 8), mat_toon('#1a1418'), parent=FLY, ink=0.003)
WM = mat_fade('#e8f4ff'); set_alpha(WM, 0.8)
WINGS = [obj('wing', g_plane(0.03, 0.018), WM, (s * 0.016, 0.01, 0), parent=FLY, ink=0, shadow=False) for s in (-1, 1)]

# ---------------- key light ----------------
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(sun)
sun.data.energy = 2.2; sun.data.color = (1.0, 0.95, 0.88); sun.data.angle = math.radians(12); sun.rotation_euler = (math.radians(38), 0, math.radians(-35))
fill = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'AREA')); S.collection.objects.link(fill)
fill.data.energy = 350; fill.data.size = 6; fill.data.color = (0.85, 0.9, 1.0); fill.location = (0, -9, 4); fill.rotation_euler = (math.radians(70), 0, 0)

# Blender stage, part 4: the sets for "The $100,000 Check Made Out to a Company That Didn't Exist".
# One group per set at its own X offset (must match SET_X in story.js). Every set: real architecture, textured ground,
# clutter in every corner, something alive, haze/DOF, story light. Story-timed prop moves come from story.js fxAt() via st['fx'].
SETS = {}; SET_X = {}; SET_LOOK = {}
def T(name, rep=(1, 1), unlit=False, alpha=False): return mat_tex(name, rep, alpha=alpha, unlit=unlit)
def SIGN(name, w, h, loc, rot=(0, 0, 0), parent=None, frame='#2b1f1c', depth=0.06):
    g_ = grp('sign_' + name, loc, rot, parent)
    obj('sb', g_box(w + 0.06, h + 0.06, depth), mat_toon(frame), (0, 0, -depth / 2 - 0.005), parent=g_, ink=0.006)
    obj('sf', g_plane(w, h), T(name, unlit=True), (0, 0, 0.002), parent=g_, ink=0)
    return g_
def plant(parent, x, z, s=1.0, pot='#c96a3a', leaf='#3f8f3a'):
    p_ = grp('plant', (x, 0, z), parent=parent)
    obj('pot', g_cyl(0.18 * s, 0.13 * s, 0.32 * s, 14), mat_toon(pot), (0, 0.16 * s, 0), parent=p_, ink=0.006)
    for k in range(6):
        a = k / 6 * 6.283; obj('lf', g_sphere(0.12 * s, 10, 8), mat_toon(leaf), (math.cos(a) * 0.1 * s, 0.42 * s + (k % 2) * 0.1 * s, math.sin(a) * 0.1 * s), parent=p_, ink=0.005, smooth=True)
    return p_
def tree(parent, x, z, s=1.0, leaf='#4f9a45'):
    t_ = grp('tree', (x, 0, z), parent=parent)
    obj('trunk', g_cyl(0.14 * s, 0.22 * s, 2.0 * s, 9), mat_toon('#6a4428'), (0, 1.0 * s, 0), parent=t_, ink=0.01)
    for k, (dx, dy, dz, r) in enumerate([(0, 2.6, 0, 1.1), (-0.7, 2.2, 0.2, 0.8), (0.75, 2.3, -0.1, 0.85), (0.1, 3.2, -0.2, 0.75)]):
        obj('crown', g_sphere(r * s, 14, 10), mat_toon(leaf if k % 2 == 0 else '#5cae4e'), (dx * s, dy * s, dz * s), parent=t_, ink=0.014, smooth=True)
    return t_
def palm(parent, x, z, s=1.0):
    p_ = grp('palm', (x, 0, z), parent=parent)
    obj('trunk', g_tube([(0, 0, 0), (0.15 * s, 0, 1.6 * s), (0.1 * s, 0, 3.4 * s)], 0.12 * s, 8), mat_toon('#8a6a44'), parent=p_, rot=(-P2, 0, 0), ink=0.008)
    for k in range(7):
        a = k / 7 * 6.283; obj('frond', g_rbox(1.4 * s, 0.04, 0.3 * s, 0.02, 1, 1.0, 1.0), mat_toon('#3f8f3a'), (0.1 * s + math.cos(a) * 0.6 * s, 3.3 * s, math.sin(a) * 0.6 * s), (0, -a, -0.45), p_, ink=0.006)
    return p_
def crate(parent, x, y, z, s=0.5, col='#b07a45', ry=0.0):
    c_ = grp('crate', (x, y, z), (0, ry, 0), parent); obj('cb', g_box(s, s, s), mat_toon(col), (0, s / 2, 0), parent=c_, ink=0.006)
    for d in (-1, 1): obj('slat', g_box(s * 1.02, s * 0.12, s * 1.02), mat_toon('#7a4a2a'), (0, s / 2 + d * s * 0.3, 0), parent=c_, ink=0)
    return c_
def window(parent, x, y, z, w=1.1, h=1.3, rot=(0, 0, 0), glass='#bfe3f6', trim='#f6f1e6', shutter=None):
    wi = grp('win', (x, y, z), rot, parent)
    obj('glass', g_box(w, h, 0.04), mat_toon(glass, 0.15, 0.6, glass, 0.15), (0, 0, 0), parent=wi, ink=0.005)
    for dx in (-w / 2, 0, w / 2): obj('mull', g_box(0.06, h + 0.06, 0.07), mat_toon(trim), (dx, 0, 0.02), parent=wi, ink=0.003)
    for dy in (-h / 2, 0, h / 2): obj('mullh', g_box(w + 0.06, 0.06, 0.07), mat_toon(trim), (0, dy, 0.02), parent=wi, ink=0.003)
    obj('sill', g_box(w + 0.3, 0.08, 0.2), mat_toon(trim), (0, -h / 2 - 0.05, 0.08), parent=wi, ink=0.005)
    obj('head', g_box(w + 0.3, 0.12, 0.12), mat_toon(trim), (0, h / 2 + 0.08, 0.05), parent=wi, ink=0.005)
    if shutter:
        for sx in (-1, 1):
            obj('shut', g_box(w * 0.42, h, 0.05), mat_toon(shutter), (sx * (w / 2 + w * 0.25), 0, 0.02), parent=wi, ink=0.006)
            for k in range(6): obj('lv', g_box(w * 0.38, 0.03, 0.06), mat_toon(shutter), (sx * (w / 2 + w * 0.25), -h / 2 + 0.12 + k * h / 6, 0.04), parent=wi, ink=0.002)
    return wi
def cloud(parent, loc, s=1.0):
    c_ = grp('cloud', loc, parent=parent)
    for k, (dx, dy, r) in enumerate([(-1.1, 0, 0.9), (0, 0.35, 1.2), (1.1, 0.05, 0.95), (0.4, -0.2, 0.8)]): obj('cp', g_sphere(r * s, 12, 8), mat_toon('#ffffff', 0.9), (dx * s, dy * s, 0), parent=c_, ink=0.01, smooth=True)
    return c_
BIRDM = mat_toon('#2b2a3a')
def bird(parent):
    b_ = grp('bird', parent=parent); obj('bb', g_sphere(0.07, 8, 6), BIRDM, parent=b_, ink=0.003)
    wings = [obj('bw', g_box(0.22, 0.015, 0.08), BIRDM, (s * 0.11, 0, 0), parent=b_, ink=0.002) for s in (-1, 1)]
    return b_, wings
def fly_birds(birds, f, cx, cy, cz, spread=6.0, sp=0.02):
    for i, (b_, wg) in enumerate(birds):
        t = f * sp + i * 1.7; b_.location = (cx + ((t * 1.3 + i * 2.1) % (2 * spread)) - spread, cy + 0.4 * math.sin(t * 2 + i), cz - i * 0.8)
        for s, w_ in zip((-1, 1), wg): w_.rotation_euler = (0, 0, s * 0.6 * math.sin(f * 0.6 + i))
def crt(parent, x, y, z, ry=0.0, screen='screen_search', s=1.0):
    c_ = grp('crt', (x, y, z), (0, ry, 0), parent)
    obj('case', g_rbox(0.5 * s, 0.42 * s, 0.46 * s, 0.04, 2, 0.9, 0.8), mat_toon('#e6dfcc'), (0, 0.21 * s, 0), parent=c_, ink=0.008)
    obj('scr', g_plane(0.38 * s, 0.29 * s), T(screen, unlit=True), (0, 0.22 * s, 0.232 * s), parent=c_, ink=0)
    obj('foot', g_box(0.3 * s, 0.04 * s, 0.3 * s), mat_toon('#cfc7b2'), (0, 0.0, 0), parent=c_, ink=0.004)
    return c_
LEDS = []
def tower(parent, x, y, z, ry=0.0, col='#d9d2bf'):
    t_ = grp('tower', (x, y, z), (0, ry, 0), parent)
    obj('tc', g_rbox(0.2, 0.46, 0.44, 0.02, 2), mat_toon(col), (0, 0.23, 0), parent=t_, ink=0.006)
    for k in range(3): obj('bay', g_box(0.16, 0.05, 0.02), mat_toon('#8a8475'), (0, 0.38 - k * 0.07, 0.225), parent=t_, ink=0.002)
    m_ = mat_emit('#56d46a', 4); LEDS.append((obj('led', g_sphere(0.012, 6, 4), m_, (0.06, 0.12, 0.225), parent=t_, ink=0, shadow=False), m_))
    return t_
def hdd(parent, x, y, z, ry=0.0):
    h_ = grp('hdd', (x, y, z), (0, ry, 0), parent); obj('hb', g_rbox(0.26, 0.06, 0.18, 0.01, 1), mat_toon('#9aa3ad', 0.3, 0.6), (0, 0.03, 0), parent=h_, ink=0.004)
    obj('hl', g_plane(0.16, 0.08), T('hdd_label', unlit=True), (0, 0.062, 0), (-P2, 0, 0), h_, ink=0); return h_
def pizzabox(parent, x, y, z, ry=0.0, n=1):
    for k in range(n): obj('pbox', g_box(0.42, 0.05, 0.42), mat_toon('#e8d4a8'), (x, y + 0.025 + k * 0.052, z), (0, ry + k * 0.12, 0), parent, ink=0.005)
def bunting(parent, x0, x1, y, z, n=14, sag=0.35):
    cols = ['#e2453c', '#f2b733', '#3f8f6f', '#3d6fb5', '#c0557a']
    pts = [(x0 + (x1 - x0) * i / 20, y - sag * math.sin(math.pi * i / 20), z) for i in range(21)]
    obj('rope', g_tube([(p[0], -p[2], p[1]) for p in pts], 0.008, 5), mat_toon('#2b1f1c'), parent=parent, rot=(-P2, 0, 0), ink=0)
    for i in range(n):
        u = (i + 0.5) / n; x = x0 + (x1 - x0) * u; yy = y - sag * math.sin(math.pi * u)
        obj('flag', g_cone(0.09, 0.22, 3), mat_toon(cols[i % 5]), (x, yy - 0.12, z), (math.pi, 0, 0), parent, ink=0.004)

# =====================================================================================================================
# 1. PORCH: a Palo Alto craftsman porch, 8 a.m. sun. Andy's car in the driveway.
SET_X['porch'] = 0; PO = grp('set_porch', (0, 0, 0)); SETS['porch'] = PO
SET_LOOK['porch'] = ('#a9cdee', 0.85, 3.0, (1.0, 0.9, 0.76))
obj('lawn', g_plane(80, 60), T('grass', (16, 12)), (0, 0, 8), (-P2, 0, 0), PO, ink=0)
obj('drive', g_plane(4.2, 30), T('driveway', (1, 7)), (6.4, 0.01, 6), (-P2, 0, 0), PO, ink=0)
obj('path', g_plane(1.6, 6), T('driveway', (1, 2)), (0, 0.01, 4.0), (-P2, 0, 0), PO, ink=0)
HO = grp('house', (0, 0, -5.2), parent=PO)
obj('hw', g_box(11, 4.6, 6), T('siding', (5, 2.5)), (0, 2.3 + 0.5, 0), parent=HO, ink=0.016)
obj('found', g_box(11.2, 0.55, 6.2), mat_toon('#8a7d6a'), (0, 0.27, 0), parent=HO, ink=0.01)
for sx in (-1, 1):
    obj('roofp', g_box(6.6, 0.18, 7.2), T('shingles', (4, 4)), (sx * 2.9, 6.1, 0), (0, 0, sx * -0.5), HO, ink=0.016)
obj('gable', g_cone(5.6, 2.4, 3), mat_toon('#f6f1e6'), (0, 5.8, 3.0), (0, 0, 0), HO, ink=0.01)
obj('chim', g_box(0.7, 2.2, 0.7), mat_toon('#a84a3a'), (3.4, 6.6, -1.2), parent=HO, ink=0.01)
for wx in (-3.6, 3.6): window(HO, wx, 2.9, 3.03, 1.3, 1.5, shutter='#2f6b5a')
window(HO, 0, 6.0, 3.1, 0.9, 0.7)
DOOR = grp('door', (0, 0.55, 3.02), parent=HO)
obj('dr', g_box(1.0, 2.2, 0.08), mat_toon('#b8282b'), (0, 1.1, 0), parent=DOOR, ink=0.008)
for dy in (0.5, 1.2): obj('pan', g_box(0.7, 0.5, 0.03), mat_toon('#9a2024'), (0, dy, 0.05), parent=DOOR, ink=0.003)
obj('knob', g_sphere(0.05, 10, 8), mat_toon('#e5c158', 0.2, 0.9), (0.36, 1.05, 0.08), parent=DOOR, ink=0.003)
obj('dtrim', g_box(1.3, 2.45, 0.06), mat_toon('#f6f1e6'), (0, 1.2, -0.03), parent=DOOR, ink=0.004)
# porch deck, steps, columns, rail, roof
obj('deck', g_box(8.4, 0.45, 3.0), T('porch_boards', (3, 1)), (0, 0.225, -0.7), parent=PO, ink=0.012)
for k in range(3): obj('step', g_box(2.2, 0.15, 0.32), T('porch_boards', (1, 0.2)), (0, 0.075 + k * 0.15, 1.18 - k * 0.32 + 0.32), parent=PO, ink=0.008)
for cx in (-3.9, -1.3, 1.3, 3.9):
    obj('col', g_cyl(0.13, 0.17, 2.6, 14), mat_toon('#f6f1e6'), (cx, 1.75, 0.65), parent=PO, ink=0.008)
    obj('cap', g_box(0.42, 0.14, 0.42), mat_toon('#f6f1e6'), (cx, 3.08, 0.65), parent=PO, ink=0.005)
    obj('base', g_box(0.4, 0.3, 0.4), mat_toon('#e9dcc0'), (cx, 0.6, 0.65), parent=PO, ink=0.005)
obj('proof', g_box(8.8, 0.22, 3.4), mat_toon('#f6f1e6'), (0, 3.26, -0.55), parent=PO, ink=0.012)
obj('proofs', g_box(9.0, 0.12, 3.6), T('shingles', (4, 1)), (0, 3.42, -0.6), (0.12, 0, 0), PO, ink=0.01)
for side in (-1, 1):
    x0, x1 = side * 1.3, side * 3.9
    obj('rail', g_box(abs(x1 - x0), 0.08, 0.1), mat_toon('#f6f1e6'), ((x0 + x1) / 2, 1.35, 0.65), parent=PO, ink=0.004)
    for k in range(9): obj('bal', g_box(0.05, 0.85, 0.05), mat_toon('#f6f1e6'), (x0 + (x1 - x0) * (k + 0.5) / 9, 0.88, 0.65), parent=PO, ink=0.002)
# porch clutter: rocking chair, doormat, plants, hanging basket, newspaper, mailbox, lantern
RCH = grp('rocker', (2.6, 0.45, -1.2), (0, -0.4, 0), PO)
obj('seat', g_box(0.6, 0.06, 0.55), mat_toon('#7a4a2a'), (0, 0.45, 0), parent=RCH, ink=0.005)
obj('back', g_box(0.6, 0.7, 0.06), mat_toon('#7a4a2a'), (0, 0.85, -0.26), (-0.15, 0, 0), RCH, ink=0.005)
for sx in (-1, 1): obj('rk', g_torus(0.5, 0.025, 20, 5, 1.2), mat_toon('#5a3420'), (sx * 0.28, 0.5, 0), (0, P2, 2.0), RCH, ink=0.003)
obj('mat', g_box(1.0, 0.02, 0.6), mat_toon('#c99a4a'), (0, 0.46, -1.4), parent=PO, ink=0.003)
for x in (1.8, 3.4): plant(PO, x, 0.2, 1.2, ['#c96a3a', '#3d6fb5', '#e2a33a'][int(abs(x)) % 3]).location[1] = 0.45
HANG = grp('hang', (-1.9, 2.6, 0.5), parent=PO); obj('ch', g_cyl(0.005, 0.005, 0.5, 4), DARKW, (0, 0.25, 0), parent=HANG, ink=0)
obj('basket', g_sphere(0.22, 12, 8), mat_toon('#a8743f'), (0, -0.05, 0), parent=HANG, ink=0.005)
for k in range(5): obj('fl', g_sphere(0.07, 8, 6), mat_toon(['#e2453c', '#f2b733', '#c0557a'][k % 3]), (math.cos(k) * 0.16, 0.12, math.sin(k) * 0.16), parent=HANG, ink=0.003)
obj('paper', g_cyl(0.06, 0.06, 0.34, 10), mat_toon('#efe9dc'), (0.9, 0.52, 0.9), (0, 0.4, P2), PO, ink=0.004)
MB = grp('mailbox', (3.6, 0, 3.4), parent=PO)
obj('post', g_box(0.1, 1.1, 0.1), mat_toon('#f6f1e6'), (0, 0.55, 0), parent=MB, ink=0.004)
obj('box', g_rbox(0.26, 0.26, 0.5, 0.1, 3), mat_toon('#3d6fb5'), (0, 1.2, 0), parent=MB, ink=0.006)
FLAG = obj('mflag', g_box(0.02, 0.22, 0.05), mat_toon('#e2453c'), (0.15, 1.3, -0.1), parent=MB, ink=0.003)
SIGN('sign_mailbox', 0.3, 0.15, (0, 0.85, 0.06), parent=MB)
SIGN('sign_parking', 0.7, 0.52, (8.8, 1.6, 2.6), (0, -0.5, 0), PO)
obj('ppost', g_box(0.06, 1.4, 0.06), mat_toon('#7d8794'), (8.8, 0.7, 2.55), parent=PO, ink=0.003)
# yard: picket fence, bushes, flowers, trees, sprinkler
for k in range(30):
    x = -14 + k * 0.42
    if -1.0 < x < 1.0: continue
    obj('pk', g_box(0.12, 0.8, 0.04), mat_toon('#fbf8f0'), (x if x < 4.6 else x + 3.6, 0.4, 5.2), parent=PO, ink=0.003)
for side in (-1, 1): obj('frail', g_box(12, 0.06, 0.03), mat_toon('#fbf8f0'), (side * 7.6, 0.55, 5.18), parent=PO, ink=0)
for k in range(9):
    x = -4.8 + k * 1.2
    if abs(x) < 1.2: continue
    obj('bush', g_sphere(0.5, 12, 8), mat_toon('#4f9a45'), (x, 0.35, 1.25), parent=PO, ink=0.01, smooth=True)
    for j in range(3): obj('flw', g_sphere(0.08, 8, 6), mat_toon(['#e2453c', '#f2b733', '#fbf8f0', '#c0557a'][(k + j) % 4]), (x + (j - 1) * 0.25, 0.75, 1.55), parent=PO, ink=0.003)
TREES_P = [tree(PO, -9, -2, 1.5), tree(PO, 11, -6, 1.8, '#5cae4e'), tree(PO, -13, 8, 1.3), palm(PO, 13.5, 2, 1.2), tree(PO, 16, 12, 1.4), palm(PO, -16, -8, 1.3)]
for k in range(6): tree(PO, -30 + k * 12, -22 - (k % 2) * 4, 1.6 + (k % 3) * 0.3)
for k in range(5):  # neighbour houses far back, hazy
    nh = grp('nh', (-26 + k * 13, 0, -30), parent=PO)
    obj('nw', g_box(7, 3.6, 5), mat_toon(['#e8c26a', '#7fb3c9', '#d9776a', '#a3c97f', '#c99ad9'][k]), (0, 1.8, 0), parent=nh, ink=0.014)
    obj('nr', g_cone(5.2, 2.0, 4), mat_toon('#7a3b2e'), (0, 4.6, 0), (0, math.pi / 4, 0), nh, ink=0.012)
SPRK = [obj('drop', g_sphere(0.03, 6, 4), mat_toon('#bfe3f6', 0.1, 0.6), parent=PO, ink=0, shadow=False) for _ in range(18)]
obj('sprinkler', g_cyl(0.05, 0.08, 0.15, 10), mat_toon('#3a3a42'), (-5.5, 0.07, 3.0), parent=PO, ink=0.003)
CLOUDS_P = [cloud(PO, (-30 + k * 14, 14 + (k % 3) * 2, -45), 1.8) for k in range(6)]
obj('skyb', g_plane(200, 70), T('sky_morning', unlit=True), (0, 30, -70), parent=PO, ink=0)
BIRDS_P = [bird(PO) for _ in range(5)]
ANDY_CAR, ANDY_WHEELS = make_car(PO, body='#c8282b', roof='#f6efe0', loc=(6.4, 0, 3.2), ry=0.0)
CARDOOR = obj('cdoor', g_rbox(0.06, 0.5, 1.2, 0.03, 2), mat_toon('#c8282b', 0.28, 0.55), (0.97, 0.75, 0.5), parent=ANDY_CAR, ink=0.008)
# the "company that doesn't exist": an empty lot with a dotted ghost building across the street (hook)
GHOST = grp('ghost', (-8.2, 0, 0.6), parent=PO)
GM = mat_fade('#9fd6f5', emit=True); set_alpha(GM, 0.35)
obj('gb', g_box(4, 5, 3), GM, (0, 2.5, 0), parent=GHOST, ink=0.0)
for e in [((-2, 0, -1.5), (-2, 5, -1.5)), ((2, 0, -1.5), (2, 5, -1.5)), ((-2, 0, 1.5), (-2, 5, 1.5)), ((2, 0, 1.5), (2, 5, 1.5)), ((-2, 5, -1.5), (2, 5, -1.5)), ((-2, 5, 1.5), (2, 5, 1.5)), ((-2, 5, 1.5), (-2, 5, -1.5)), ((2, 5, 1.5), (2, 5, -1.5))]:
    a, b = e; n = 9
    for k in range(n):
        u = (k + 0.25) / n; p0 = [a[i] + (b[i] - a[i]) * u for i in range(3)]
        obj('dash', g_sphere(0.07, 6, 4), mat_toon('#2a6fd1'), tuple(p0), parent=GHOST, ink=0)
SIGN('sign_engine20', 1.6, 0.53, (0, 5.6, 1.6), parent=GHOST)   # replaced visually by a "GOOGLE INC.?" placard on the ghost (texture below)
obj('lotsign_post', g_box(0.08, 1.6, 0.08), mat_toon('#7a4a2a'), (2.6, 0.8, 1.8), parent=GHOST, ink=0.003)
SIGN('stamp_void', 1.0, 0.5, (2.6, 1.7, 1.84), parent=GHOST)

# =====================================================================================================================
# 2. DORM: a 1998 Stanford dorm room drowning in computers. Bunk beds for the servers.
SET_X['dorm'] = 60; DO = grp('set_dorm', (60, 0, 0)); SETS['dorm'] = DO
SET_LOOK['dorm'] = ('#f0dcc0', 0.9, 2.2, (1.0, 0.92, 0.8))
obj('fl', g_plane(9, 8), T('carpet_dorm', (5, 5)), (0, 0, 0), (-P2, 0, 0), DO, ink=0)
for nm, loc, rot, w_ in [('wb', (0, 3.0, -4), (0, 0, 0), 9), ('wl', (-4.5, 3.0, 0), (0, P2, 0), 8), ('wr', (4.5, 3.0, 0), (0, -P2, 0), 8)]:
    obj(nm, g_plane(w_, 6.0), T('wall_dorm', (3, 2)), loc, rot, DO, ink=0)
obj('NOCEIL', g_plane(9, 8), mat_toon('#efe6d2'), (0, 3.2, 0), (P2, 0, 0), DO, ink=0)
obj('skirt', g_box(9, 0.14, 0.05), mat_toon('#7a5a3a'), (0, 0.07, -3.97), parent=DO, ink=0.004)
# window with blinds and a campus view (palms + red-roof tower)
WINF = window(DO, 2.4, 1.85, -3.96, 1.8, 1.3, glass='#bfe3f6')
for k in range(8): obj('blind', g_box(1.8, 0.03, 0.04), mat_toon('#f6f1e6'), (2.4, 2.45 - k * 0.07, -3.9), (0.5, 0, 0), DO, ink=0)
VIEW = grp('view', (2.4, 0, -9), parent=DO)
obj('vsky', g_plane(14, 8), T('sky_morning', unlit=True), (0, 3, -3), parent=VIEW, ink=0)
for k in range(4): palm(VIEW, -3 + k * 2.2, -1 - (k % 2), 0.9)
obj('twr', g_box(1.0, 4.2, 1.0), mat_toon('#efe2c8'), (1.2, 2.1, -2.5), parent=VIEW, ink=0.01); obj('twrr', g_cone(0.85, 1.0, 4), mat_toon('#c0483a'), (1.2, 4.7, -2.5), (0, math.pi / 4, 0), VIEW, ink=0.01)
# BUNK BEDS FOR COMPUTERS (the joke): two mattresses, each with a row of towers and a CRT, plus a pillow
BB = grp('bunk', (-2.7, 0, -2.8), parent=DO)
for px in (-1.05, 1.05):
    for pz in (-0.48, 0.48): obj('bpost', g_box(0.08, 2.4, 0.08), mat_toon('#8a5a34'), (px, 1.2, pz), parent=BB, ink=0.005)
for lvl, y in enumerate((0.45, 1.55)):
    obj('mattress', g_rbox(2.0, 0.2, 0.9, 0.05, 2), mat_toon(['#3d6fb5', '#e2a33a'][lvl]), (0, y, 0), parent=BB, ink=0.008)
    obj('frame', g_box(2.16, 0.08, 1.0), mat_toon('#8a5a34'), (0, y - 0.12, 0), parent=BB, ink=0.004)
    obj('pillow', g_rbox(0.4, 0.12, 0.6, 0.05, 2), mat_toon('#fbf8f0'), (-0.75, y + 0.15, 0), parent=BB, ink=0.004)
    for k in range(3): tower(BB, -0.35 + k * 0.28, y + 0.1, 0.05, 0.0, ['#d9d2bf', '#cfc7b2', '#e6dfcc'][k])
    crt(BB, 0.72, y + 0.1, 0.0, 0.0, 'screen_code', 0.8)
obj('ladder', g_box(0.4, 1.8, 0.04), mat_toon('#8a5a34'), (1.2, 0.9, 0.5), (0.15, 0, 0), BB, ink=0.004)
SIGN('sign_bedroom', 1.1, 0.39, (-2.7, 2.65, -3.25), (0, 0, 0.04), DO)
# desk with CRT (the search engine), keyboard, HDD stacks, pizza boxes, lava lamp, fan
desk(DO, 1.4, -2.9, w=2.4, d=0.8)
crt(DO, 1.2, 0.75, -3.0, 0.0, 'screen_search', 1.15); tower(DO, 2.3, 0.75, -3.0); tower(DO, 0.2, 0.75, -3.0, 0.0, '#cfc7b2')
obj('kb', g_box(0.6, 0.03, 0.2), mat_toon('#e6dfcc'), (1.2, 0.77, -2.6), parent=DO, ink=0.004)
for k in range(12): obj('key', g_box(0.04, 0.012, 0.04), mat_toon('#cfc7b2'), (0.96 + (k % 6) * 0.09, 0.79, -2.66 + (k // 6) * 0.07), parent=DO, ink=0)
for k in range(5): hdd(DO, 2.5 + (k % 2) * 0.05, 0.75 + k * 0.062, -2.6, k * 0.15)
for k in range(9): hdd(DO, 3.6 + (k % 3) * 0.3, (k // 3) * 0.062, -3.4 + (k % 2) * 0.1, k * 0.4)
pizzabox(DO, -0.6, 0, -1.4, 0.3, 5); pizzabox(DO, 3.8, 0, -1.0, -0.2, 3)
LAVA_M = mat_emit('#ff6a3d', 2.5); obj('lavab', g_cyl(0.05, 0.08, 0.1, 10), mat_toon('#3d6fb5'), (0.0, 0.8, -3.2), parent=DO, ink=0.003)
obj('lavag', g_cyl(0.035, 0.06, 0.28, 12), mat_toon('#ffd0a8', 0.1, 0.5, '#ff9a5a', 0.4), (0.0, 1.0, -3.2), parent=DO, ink=0.003)
LAVA = [obj('blob', g_sphere(0.022, 8, 6), LAVA_M, (0.0, 0.95, -3.2), parent=DO, ink=0, shadow=False) for _ in range(3)]
FAN = grp('fan', (-0.8, 2.95, -1.0), parent=DO); obj('fhub', g_cyl(0.08, 0.08, 0.14, 10), mat_toon('#f6f1e6'), (0, 0, 0), parent=FAN, ink=0.004)
FANB = grp('fanb', (0, -0.06, 0), parent=FAN)
for k in range(4): obj('blade', g_box(0.7, 0.015, 0.14), mat_toon('#a8743f'), (math.cos(k * P2) * 0.38, 0, math.sin(k * P2) * 0.38), (0, -k * P2, 0), FANB, ink=0.003)
# posters, cables, crates of drives, beanbag
SIGN('poster_band', 0.6, 0.84, (-0.4, 1.9, -3.97), parent=DO); SIGN('poster_math', 0.6, 0.84, (4.47, 1.8, -1.6), (0, -P2, 0), DO)
for k in range(6): obj('cable', g_tube([(0.2 + k * 0.4, 3.0 + k * 0.1, 0.0), (1.0 + k * 0.3, 1.4, 0.0), (1.6 + k * 0.2, 2.6, 0.0)], 0.012, 5), mat_toon(['#2b1f1c', '#3d6fb5', '#e2453c'][k % 3]), parent=DO, rot=(-P2, 0, 0), ink=0)
crate(DO, -3.9, 0, -0.6, 0.6, '#c9a46a'); crate(DO, -3.85, 0.6, -0.55, 0.45, '#b07a45', 0.3)
obj('beanbag', g_sphere(0.55, 14, 10), mat_toon('#8a3fd1'), (-1.6, 0.32, 0.4), parent=DO, ink=0.01, smooth=True)
obj('rug', g_circle(1.2), mat_toon('#f2b733'), (0.6, 0.006, -0.6), (-P2, 0, 0), DO, ink=0)
CREDIT = grp('credit', (0.6, 0.8, -2.5), parent=DO)   # credit cards spilling on the desk (story FX)
for k in range(4): obj('cc', g_plane(0.17, 0.11), T('card_maxed', unlit=True), (k * 0.06 - 0.1, 0.0, k * 0.02), (-P2 + 0.2, 0, k * 0.3), CREDIT, ink=0)

# =====================================================================================================================
# 3. EXPO: "Search Engine Expo 1998": twenty rival booths and the librarian's desk. The mockers live here.
SET_X['expo'] = 120; EX = grp('set_expo', (120, 0, 0)); SETS['expo'] = EX
SET_LOOK['expo'] = ('#f2e6d6', 0.9, 2.4, (1.0, 0.94, 0.84))
obj('fl', g_plane(26, 18), T('expo_carpet', (6, 4)), (0, 0, 0), (-P2, 0, 0), EX, ink=0)
obj('wb', g_plane(26, 7), mat_toon('#3b4a6b'), (0, 3.5, -7), parent=EX, ink=0)
for k in range(9): obj('truss', g_box(0.12, 6.8, 0.12), mat_toon('#c6cfdb', 0.3, 0.6), (-12 + k * 3, 3.4, -6.8), parent=EX, ink=0.004)
obj('trussh', g_box(26, 0.16, 0.16), mat_toon('#c6cfdb', 0.3, 0.6), (0, 5.4, -3), parent=EX, ink=0.004)
SIGN('sign_expo', 6.4, 1.44, (0, 4.6, -2.95), (0.05, 0, 0), EX, '#f2c14e')
BOOTHS = [('sign_findo', '#e2453c', -6.0), ('sign_seekr', '#3f8f6f', -2.6), ('sign_lookup', '#8a3fd1', 2.6), ('sign_engine20', '#f2b733', 6.0)]
for nm, col, x in BOOTHS:
    bo = grp('booth', (x, 0, -4.6), parent=EX)
    obj('back', g_box(3.0, 2.6, 0.1), mat_toon(col), (0, 1.3, -0.6), parent=bo, ink=0.01)
    obj('counter', g_rbox(2.2, 1.0, 0.6, 0.05, 2), mat_toon('#f6f1e6'), (0, 0.5, 0.4), parent=bo, ink=0.01)
    obj('ctop', g_box(2.3, 0.06, 0.7), mat_toon(col), (0, 1.03, 0.4), parent=bo, ink=0.005)
    SIGN(nm, 1.8, 0.6, (0, 2.85, -0.5), parent=bo)
    crt(bo, -0.6, 1.06, 0.35, 0.3, 'screen_search', 0.8)
    for k in range(5): obj('flyer', g_box(0.18, 0.01, 0.25), mat_toon(['#fbf8f0', '#f2c14e', '#bfe3f6'][k % 3]), (0.3 + k * 0.12, 1.07 + k * 0.01, 0.4), (0, k * 0.3, 0), bo, ink=0.002)
    for k in range(3): obj('balloon', g_sphere(0.22, 12, 10), mat_toon(['#e2453c', '#f2b733', '#3d6fb5'][k], 0.2, 0.7), (1.2 + k * 0.15, 2.4 + k * 0.3, 0.2), parent=bo, ink=0.005, smooth=True)
for k in range(16): obj('mini', g_box(0.9, 0.5, 0.05), mat_toon(['#e2453c', '#3f8f6f', '#8a3fd1', '#f2b733', '#3d6fb5', '#c0557a'][k % 6]), (-11 + k * 1.45, 5.95, -6.9), parent=EX, ink=0.004)
bunting(EX, -12, 12, 5.2, -1.0, 30, 0.6); bunting(EX, -12, 12, 4.8, 2.0, 30, 0.5)
LIB = grp('library', (9.5, 0, -0.5), (0, -0.6, 0), EX)    # the librarian's desk
obj('ldesk', g_rbox(2.4, 1.0, 0.8, 0.04, 2), mat_toon('#7a4a2a'), (0, 0.5, 0.4), parent=LIB, ink=0.01)
shelf(LIB, -0.8, -0.8, 0.0, 4, 1.4); shelf(LIB, 0.8, -0.8, 0.0, 4, 1.4)
SIGN('sign_librarian', 1.8, 0.63, (0, 2.6, -0.6), parent=LIB, frame='#7a4a2a')
books(LIB, 0, 1.0, 0.4, 6, 0.8); obj('bell', g_sphere(0.08, 10, 8), mat_toon('#e5c158', 0.2, 0.9), (-0.8, 1.06, 0.5), parent=LIB, ink=0.004)
for k in range(6): obj('lamp', g_cyl(0.25, 0.15, 0.3, 12), mat_emit('#fff1c4', 2.0), (-10 + k * 4, 5.7, 1.5), parent=EX, ink=0.006)
EXCONF = [obj('conf', g_box(0.05, 0.005, 0.08), mat_toon(['#e2453c', '#f2b733', '#3d6fb5', '#3f8f6f'][k % 4]), parent=EX, ink=0, shadow=False) for k in range(40)]

# =====================================================================================================================
# 4. DRAWER: the desk drawer where the $100,000 check waits for weeks. Macro set; the founders lean in from behind.
SET_X['drawer'] = 180; DW = grp('set_drawer', (180, 0, 0)); SETS['drawer'] = DW
SET_LOOK['drawer'] = ('#e8d2b6', 0.85, 1.8, (1.0, 0.88, 0.7))
obj('fl', g_plane(10, 8), T('carpet_dorm', (5, 4)), (0, 0, 0), (-P2, 0, 0), DW, ink=0)
obj('wb', g_plane(10, 6.0), T('wall_dorm', (3, 2)), (0, 3.0, -3), parent=DW, ink=0)
SIGN('sign_calendar', 0.5, 0.62, (0.9, 1.55, -2.97), parent=DW)
CAL_PAGES = [obj('page', g_plane(0.5, 0.5), mat_toon('#fbf6e8'), (0.9, 1.5, -2.95 + k * 0.004), parent=DW, ink=0.002) for k in range(5)]
DK = grp('desk', (0, 0, -0.8), parent=DW)
obj('dtop', g_box(2.2, 0.06, 1.0), T('wood_floor', (2, 1)), (0, 0.76, 0), parent=DK, ink=0.01)
obj('dside', g_box(0.06, 0.74, 1.0), mat_toon('#8a5a34'), (-1.07, 0.37, 0), parent=DK, ink=0.008)
obj('dped', g_box(0.7, 0.74, 1.0), mat_toon('#8a5a34'), (0.75, 0.37, 0), parent=DK, ink=0.008)
DRAWER = grp('drawer', (0.0, 0.62, 0.0), parent=DK)
obj('dbot', g_box(1.1, 0.02, 0.8), T('wood_floor', (1, 1)), (0, -0.1, 0), parent=DRAWER, ink=0.004)
for sx in (-1, 1): obj('dsd', g_box(0.02, 0.2, 0.8), mat_toon('#a06a3a'), (sx * 0.55, 0, 0), parent=DRAWER, ink=0.004)
obj('dbk', g_box(1.1, 0.2, 0.02), mat_toon('#a06a3a'), (0, 0, -0.4), parent=DRAWER, ink=0.004)
obj('dfront', g_box(1.2, 0.26, 0.04), mat_toon('#b07a45'), (0, 0, 0.42), parent=DRAWER, ink=0.008)
obj('dknob', g_sphere(0.035, 10, 8), mat_toon('#e5c158', 0.2, 0.9), (0, 0, 0.46), parent=DRAWER, ink=0.003)
CHECK_D = obj('checkd', g_plane(0.42, 0.18), T('check', unlit=True), (0.05, -0.085, 0.02), (-P2, 0, 0.12), DRAWER, ink=0)
obj('pencil', g_cyl(0.008, 0.008, 0.3, 6), mat_toon('#f2b733'), (-0.3, -0.08, 0.2), (0, 0, P2), DRAWER, ink=0.002)
for k in range(5): obj('clip', g_torus(0.02, 0.003, 12, 4), mat_toon('#c6cfdb', 0.2, 0.9), (-0.35 + k * 0.05, -0.085, -0.15), (P2, 0, 0), DRAWER, ink=0)
obj('sticky', g_box(0.1, 0.01, 0.1), mat_toon('#f2e35a'), (0.35, -0.085, -0.2), (0, 0.4, 0), DRAWER, ink=0.002)
obj('ribbon', g_box(0.03, 0.004, 0.32), mat_toon('#e2453c'), (0.05, -0.078, 0.02), (0, 0.12, 0), DRAWER, ink=0.001)  # the "bookmark"
for k in range(4): obj('dcoin', g_cyl(0.025, 0.025, 0.006, 14), COINM[0], (0.3 + k * 0.03, -0.085 + k * 0.006, 0.15), parent=DRAWER, ink=0.002)
DUST = [obj('dust', g_sphere(0.006, 4, 3), mat_emit('#fff1c4', 1.5), parent=DW, ink=0, shadow=False) for _ in range(30)]
crt(DK, -0.6, 0.79, -0.25, 0.2, 'screen_search', 0.9); hdd(DK, 0.5, 0.79, -0.2, 0.3); pizzabox(DK, 0.45, 0.79, 0.2, 0.5, 2)
lamp(DW, 0, 2.4, 0.8, energy=140); SUN_DW = lamp(DW, 2.0, 2.0, -1.6, energy=90, col=(1.0, 0.85, 0.6))
window(DW, -1.9, 1.7, -2.96, 1.2, 1.0)

# =====================================================================================================================
# 5. BANK: where the check bounces off a company that doesn't exist, then gets cashed once Google Inc. is born.
SET_X['bank'] = 240; BK = grp('set_bank', (240, 0, 0)); SETS['bank'] = BK
SET_LOOK['bank'] = ('#efe2c8', 0.9, 2.0, (1.0, 0.92, 0.78))
obj('fl', g_plane(18, 14), T('marble', (6, 5)), (0, 0, 0), (-P2, 0, 0), BK, ink=0)
for nm, loc, rot, w_ in [('wb', (0, 2.5, -6), (0, 0, 0), 18), ('wl', (-9, 2.5, 0), (0, P2, 0), 14), ('wr', (9, 2.5, 0), (0, -P2, 0), 14)]:
    obj(nm, g_plane(w_, 8), T('bank_wall', (5, 2.2)), (loc[0], 4.0, loc[2]), rot, BK, ink=0)
obj('NOCEIL', g_plane(18, 14), mat_toon('#f6efe0'), (0, 5, 0), (P2, 0, 0), BK, ink=0)
SIGN('sign_bank', 5.0, 1.03, (0, 4.1, -5.95), parent=BK, frame='#e5c158')
CTR = grp('counter', (0, 0, -2.2), parent=BK)
obj('cb', g_rbox(7.0, 1.15, 0.8, 0.04, 2), mat_toon('#5a3420'), (0, 0.575, 0), parent=CTR, ink=0.012)
obj('ctop', g_box(7.2, 0.08, 0.95), T('marble', (3, 0.4)), (0, 1.19, 0), parent=CTR, ink=0.006)
for k in range(28): obj('bar', g_cyl(0.015, 0.015, 1.2, 6), mat_toon('#e5c158', 0.2, 0.9), (-3.4 + k * 0.252, 1.83, -0.2), parent=CTR, ink=0)
obj('barr', g_box(7.0, 0.06, 0.06), mat_toon('#e5c158', 0.2, 0.9), (0, 2.45, -0.2), parent=CTR, ink=0.004)
for wx in (-1.6, 1.6): obj('wgap', g_box(0.9, 0.7, 0.05), mat_toon('#efe2c8'), (wx, 1.6, -0.22), parent=CTR, ink=0.004)
SIGN('sign_teller', 0.8, 0.375, (1.6, 1.45, 0.42), (-0.15, 0, 0), CTR)
STAMP = grp('stamp', (1.2, 1.25, -2.0), parent=BK)
obj('sh', g_cyl(0.05, 0.06, 0.22, 10), mat_toon('#5a3420'), (0, 0.18, 0), parent=STAMP, ink=0.003); obj('sk', g_sphere(0.07, 10, 8), mat_toon('#5a3420'), (0, 0.32, 0), parent=STAMP, ink=0.003)
obj('sbase', g_box(0.22, 0.06, 0.14), mat_toon('#2b7a3a'), (0, 0.04, 0), parent=STAMP, ink=0.003)
STAMPMARK = obj('smark', g_plane(0.5, 0.5), T('stamp_inc', alpha=True, unlit=True), (1.2, 1.234, -2.0), (-P2, 0, 0), BK, ink=0)
VOIDMARK = obj('vmark', g_plane(0.5, 0.25), T('stamp_void', alpha=True, unlit=True), (-1.4, 1.234, -2.0), (-P2, 0, 0.2), BK, ink=0)
CHECK_B = obj('checkb', g_plane(0.62, 0.27), T('check', unlit=True), (-1.4, 1.232, -2.0), (-P2, 0, 0.1), BK, ink=0)
VAULT = grp('vault', (5.2, 0, -5.9), parent=BK)
obj('vring', g_torus(1.35, 0.18, 40, 10), mat_toon('#a8acb4', 0.25, 0.8), (0, 1.7, 0.1), parent=VAULT, ink=0.012)
VDOOR = grp('vdoor', (0, 1.7, 0.2), parent=VAULT); obj('vd', g_cyl(1.25, 1.25, 0.3, 40), mat_toon('#c6cbd3', 0.25, 0.8), (0, 0, 0), (P2, 0, 0), VDOOR, ink=0.012)
VWHEEL = grp('vwheel', (0, 0, 0.2), parent=VDOOR)
for k in range(3): obj('spoke', g_box(1.2, 0.06, 0.06), mat_toon('#e5c158', 0.2, 0.9), (0, 0, 0), (0, 0, k * math.pi / 3), VWHEEL, ink=0.003)
obj('hubv', g_sphere(0.1, 10, 8), mat_toon('#e5c158', 0.2, 0.9), parent=VWHEEL, ink=0.003)
for i in range(6):
    for j in range(5): obj('dbox', g_box(0.5, 0.3, 0.05), mat_toon('#b6bcc6', 0.3, 0.7), (-7.5 + i * 0.55, 0.8 + j * 0.34, -5.95), parent=BK, ink=0.003)
CLOCK = grp('clock', (-4.5, 3.6, -5.95), parent=BK); obj('cf', g_cyl(0.45, 0.45, 0.06, 32), mat_toon('#fbf6e8'), (0, 0, 0), (P2, 0, 0), CLOCK, ink=0.008)
HANDS = [obj('hand', g_box(0.03, l, 0.02), mat_toon('#2b1f1c'), (0, l / 2, 0.05), parent=grp('hp', (0, 0, 0), parent=CLOCK), ink=0) for l in (0.25, 0.38)]
for x in (-3.0, 3.0):
    for z in (1.5,): obj('post', g_cyl(0.05, 0.08, 1.0, 10), mat_toon('#e5c158', 0.2, 0.9), (x, 0.5, z), parent=BK, ink=0.004)
obj('rope', g_tube([(-3.0, -1.5, 0.95), (0, -1.5, 0.75), (3.0, -1.5, 0.95)], 0.03, 6), mat_toon('#b8282b'), parent=BK, rot=(-P2, 0, 0), ink=0.003)
for x in (-7.5, 7.5): palm(BK, x, -4.5, 0.55)
BFAN = grp('bfan', (0, 4.7, 0), parent=BK)
for k in range(4): obj('blade', g_box(1.2, 0.02, 0.2), mat_toon('#5a3420'), (math.cos(k * P2) * 0.6, 0, math.sin(k * P2) * 0.6), (0, -k * P2, 0), BFAN, ink=0.003)
lamp(BK, 0, 4.2, 0, energy=300)

# =====================================================================================================================
# 6. PIZZA: the founders slice their company like a pizza and sell the slices. Seed, Series A, the planet.
SET_X['pizza'] = 300; PZ = grp('set_pizza', (300, 0, 0)); SETS['pizza'] = PZ
SET_LOOK['pizza'] = ('#ffe9c8', 0.95, 2.6, (1.0, 0.9, 0.74))
obj('fl', g_plane(24, 18), T('marble', (8, 6)), (0, 0, 0), (-P2, 0, 0), PZ, ink=0)
obj('wb', g_plane(24, 8), T('wall_dorm', (6, 2)), (0, 4, -7), parent=PZ, ink=0)
SIGN('sign_pizza', 3.0, 1.73, (0, 3.6, -6.9), parent=PZ, frame='#b8282b')
for k in range(5): obj('awn', g_box(1.6, 0.5, 0.6), mat_toon('#e2453c' if k % 2 else '#fbf6e8'), (-3.2 + k * 1.6, 5.1, -6.5), (0.4, 0, 0), PZ, ink=0.006)
obj('oven', g_cyl(1.4, 1.6, 2.0, 24, True), mat_toon('#c0483a'), (-5.5, 1.0, -5.5), parent=PZ, ink=0.012)
obj('ovenm', g_sphere(1.4, 20, 10), mat_toon('#c0483a'), (-5.5, 2.0, -5.5), parent=PZ, ink=0.012, smooth=True)
FIRE_M = mat_emit('#ff8a3d', 6); obj('ovenmouth', g_box(1.0, 0.7, 0.2), FIRE_M, (-5.5, 1.1, -4.0), parent=PZ, ink=0.004)
FLAMES = [obj('flame', g_cone(0.12, 0.35, 8), mat_emit('#ffb84a', 5), (-5.8 + k * 0.15, 1.0, -4.0), parent=PZ, ink=0, shadow=False) for k in range(4)]
TABLE = grp('table', (0, 0, -0.6), parent=PZ)
obj('tt', g_cyl(1.9, 1.9, 0.08, 40), T('checker_cloth', (6, 6)), (0, 0.9, 0), parent=TABLE, ink=0.01)
obj('tl', g_cyl(0.15, 0.25, 0.9, 12), mat_toon('#5a3420'), (0, 0.45, 0), parent=TABLE, ink=0.008)
PIZZA = grp('pizza', (0, 0.96, -0.6), parent=PZ)     # 8 wedges that lift out as slices are sold
PZ_TOP = T('pizza_top'); PZ_CRUST = mat_toon('#d89a4a')
def g_wedge(r, a0, a1, h, seg=8):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); c0 = bm.verts.new((0, 0, 0)); c1 = bm.verts.new((0, h, 0))
    A = [bm.verts.new((math.cos(a0 + (a1 - a0) * i / seg) * r, 0, math.sin(a0 + (a1 - a0) * i / seg) * r)) for i in range(seg + 1)]
    Bv = [bm.verts.new((v.co.x, h, v.co.z)) for v in A]
    for i in range(seg):
        ft = bm.faces.new([c1, Bv[i + 1], Bv[i]])
        for l in ft.loops: x, _, z = l.vert.co; l[uv].uv = (0.5 + x / (2 * r), 0.5 - z / (2 * r))
        bm.faces.new([c0, A[i], A[i + 1]]); bm.faces.new([A[i], Bv[i], Bv[i + 1], A[i + 1]])
    bm.faces.new([c0, c1, Bv[0], A[0]]); bm.faces.new([c0, A[-1], Bv[-1], c1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
WEDGES = []
for k in range(8):
    wg = grp('wedge', (0, 0, 0), parent=PIZZA); a0 = k / 8 * 2 * math.pi
    o_ = obj('w', g_wedge(1.5, a0, a0 + 2 * math.pi / 8, 0.12), [PZ_TOP], parent=wg, ink=0.01)
    WEDGES.append((wg, a0 + math.pi / 8))
FLAG_SEED = SIGN('flag_seed', 0.5, 0.37, (-1.0, 0.5, 0.4), parent=WEDGES[3][0]); obj('fp', g_cyl(0.01, 0.01, 0.6, 4), DARKW, (0, 0.2, -0.01), parent=FLAG_SEED, ink=0)
FLAG_A = SIGN('flag_seriesA', 0.66, 0.33, (1.0, 0.5, 0.4), parent=WEDGES[0][0]); obj('fp', g_cyl(0.01, 0.01, 0.6, 4), DARKW, (0, 0.2, -0.01), parent=FLAG_A, ink=0)
CUTTER = grp('cutter', (0, 1.4, 0.4), parent=PZ); obj('cw', g_cyl(0.18, 0.18, 0.02, 24), mat_toon('#c6cfdb', 0.2, 0.9), (0, 0, 0), (0, 0, P2), CUTTER, ink=0.004); obj('ch', g_box(0.05, 0.4, 0.05), mat_toon('#b8282b'), (0, 0.25, 0), parent=CUTTER, ink=0.003)
for x in (-8, 8): plant(PZ, x, -5.5, 1.6)
for k in range(4): crate(PZ, 6.5 + (k % 2) * 0.6, (k // 2) * 0.55, -5.0, 0.55, '#c9a46a', k * 0.3)
STEAM = PUFFS[:6]
# space backdrop for "the pizza grows to the size of a planet" (revealed by fx 'space')
PZ_SHOP = [c_ for c_ in PZ.children if c_ is not PIZZA]   # everything of the pizzeria except the pizza: hidden in space mode
SPACE = grp('space', (0, 0, 0), parent=PZ)
obj('sdome', g_sphere(150, 32, 16), T('space', (3, 2), unlit=True), (0, 0, 0), parent=SPACE, ink=0, shadow=False)
STARS = [obj('star', g_octa(0.6), mat_emit('#fff6c8', 6), ((R() - 0.5) * 160, R() * 70 - 10, -60 - R() * 60), parent=SPACE, ink=0, shadow=False) for _ in range(40)]
MOON = obj('moon', g_sphere(6, 24, 16), mat_toon('#e8e2f2'), (-45, 30, -90), parent=SPACE, ink=0.03, smooth=True)
BILLION = SIGN('flag_billion', 4.0, 1.0, (0, 6.0, -3.0), parent=PZ, frame='#e5c158')

# ---------- story-driven 3D props: story.js fxAt(f).pose = {name: [x, y, z, rx, ry, rz, s]} in set-local coords ----------
MOV = {}
def movable(name, parent, bm, mats, ink=0.004):
    g_ = grp('mov_' + name, (0, -50, 0), parent=parent); obj(name, bm, mats, parent=g_, ink=ink); MOV[name] = g_; return g_
movable('check_p', PO, g_plane(0.62, 0.27), T('check', unlit=True), ink=0)       # the hero check on the porch
movable('check_s', PZ, g_plane(0.62, 0.27), T('check', unlit=True), ink=0)       # the check fluttering past the pizza planet
movable('check_b', BK, g_plane(0.62, 0.27), T('check', unlit=True), ink=0)       # the check carried to the counter
movable('void_b', BK, g_plane(0.5, 0.25), T('stamp_void', alpha=True, unlit=True), ink=0)
movable('slice_seed', PZ, g_wedge(1.5, 0, 2 * math.pi / 8, 0.12), [PZ_TOP], ink=0.01)
MOV['billion'] = BILLION
SHOCKR = [obj('shock', g_torus(1.0, 0.04, 40, 6), mat_toon('#f2c14e', 0.3, 0.5, '#f2c14e', 1.5), (0, -50, 0), parent=ROOT, ink=0, shadow=False) for _ in range(2)]

def _hide(o, v):
    o.hide_render = not v
    for c in o.children_recursive: c.hide_render = not v

def animate_sets(f, setname, fx=None):
    """Per-frame life + story-timed props. fx comes from story.js fxAt(f): {name: value}."""
    fx = fx or {}
    t = f / 30.0
    sx = SET_X[setname]
    for nm, g_ in MOV.items():
        v = fx.get('pose', {}).get(nm)
        if v: g_.location = (v[0], v[1], v[2]); g_.rotation_euler = (v[3], v[4], v[5]); g_.scale = (v[6],) * 3; _hide(g_, True)
        else: g_.location = (0, -50, 0); _hide(g_, False)
    # money rain / coin burst from the 3D FX pool (FXG sits at the set's X)
    rain = fx.get('rain'); burst = fx.get('burst')
    for i, c in enumerate(COINS):
        o_, r_ = c['o'], c['r']
        if rain and i < int(rain[3]):
            u = (t * (0.35 + r_[0] * 0.3) + r_[1]) % 1.0
            o_.location = (rain[0] + (r_[2] - 0.5) * rain[4], rain[1] + (1 - u) * rain[5] - rain[5] * 0.3, rain[2] + (r_[3] - 0.5) * rain[4] * 0.6); o_.rotation_euler = (t * 6 + i, t * 4 * r_[4], i); o_.scale = (rain[6],) * 3; o_.hide_render = False
        elif burst and i < 30:
            k = burst[3]; a = r_[0] * 6.283; v_ = 1.2 + r_[1] * 1.6
            o_.location = (burst[0] + math.cos(a) * v_ * k, burst[1] + (2.6 * k - 4.9 * k * k) * (0.6 + r_[2]), burst[2] + math.sin(a) * v_ * k * 0.6); o_.rotation_euler = (k * 20 + i, k * 9, 0); o_.scale = (burst[4],) * 3; o_.hide_render = not (0 < k < 1)
        else: o_.hide_render = True
    for i, b in enumerate(BILLS):
        o_, r_ = b['o'], b['r']
        if rain and i < 12:
            u = (t * (0.18 + r_[0] * 0.15) + r_[1]) % 1.0
            o_.location = (rain[0] + (r_[2] - 0.5) * rain[4] + 0.4 * math.sin(t * 2 + i), rain[1] + (1 - u) * rain[5] - rain[5] * 0.3, rain[2] + (r_[3] - 0.5) * rain[4] * 0.5); o_.rotation_euler = (math.sin(t * 3 + i) * 0.8, t * 1.5 + i, math.cos(t * 2.5 + i) * 0.6); o_.scale = (rain[6] * 3,) * 3; o_.hide_render = False
        else: o_.hide_render = True
    for i, r_ in enumerate(SHOCKR):     # impact rings (3D) at fx.ring = [x, y, z, t] in world coords
        v = fx.get('ring')
        if v and 0 < v[3] < 1: k = v[3] + i * 0.15; r_.location = (v[0], v[1], v[2]); r_.scale = (0.2 + k * 1.2,) * 3; r_.rotation_euler = (P2 * 0.0, 0, 0); r_.hide_render = False
        else: r_.hide_render = True
    if setname == 'porch':
        for i, c in enumerate(CLOUDS_P): c.location = (-30 + i * 14 + t * 0.25, c.location[1], c.location[2])
        fly_birds(BIRDS_P, f, 0, 9, -14)
        for i, tr_ in enumerate(TREES_P): tr_.rotation_euler = (0.012 * math.sin(t * 1.3 + i), 0, 0.012 * math.cos(t * 1.1 + i))
        HANG.rotation_euler = (0.06 * math.sin(t * 2.1), 0, 0.05 * math.sin(t * 1.7))
        RCH.rotation_euler = (0.05 * math.sin(t * 2.6), -0.4, 0)
        for i, d in enumerate(SPRK):
            u = ((t * 1.2 + i / len(SPRK)) % 1.0); a = i * 0.7 + t * 0.8
            d.location = (-5.5 + math.cos(a) * u * 2.4, 0.15 + 1.6 * u * (1 - u) * 2, 3.0 + math.sin(a) * u * 2.4)
        cd = fx.get('cardoor', 0.0); CARDOOR.rotation_euler = (0, -1.1 * cd, 0)
        ANDY_CAR.location = (6.4, 0.02 * math.sin(t * 9) * fx.get('carshake', 0), 3.2)
        _hide(GHOST, fx.get('ghost', 0) > 0); GHOST.scale = (1, max(0.01, fx.get('ghost', 0)), 1); GHOST.location = (-8.2, 0, 0.6)
        FLAG.rotation_euler = (0, 0, 1.2 * fx.get('mailflag', 0))
    elif setname == 'dorm':
        FANB.rotation_euler = (0, t * 9.0, 0)
        for i, b in enumerate(LAVA): b.location = (0.0, 0.92 + 0.1 * (0.5 + 0.5 * math.sin(t * 0.9 + i * 2.1)), -3.2)
        for i, (o_, m_) in enumerate(LEDS): m_.node_tree.nodes['Emission'].inputs[1].default_value = 6.0 if (int(t * 7 + i * 3) % 3) else 0.3
        _hide(CREDIT, fx.get('cards', 0) > 0)
        for i, c in enumerate(CREDIT.children): c.location = (i * 0.06 - 0.1, 0.25 * (1 - fx.get('cards', 0)) * (1 + i * 0.3), i * 0.02)
        BB.location = (-2.7, 0, -2.8); BB.rotation_euler = (0, 0, 0.012 * math.sin(t * 17) * fx.get('bunkshake', 0))
    elif setname == 'expo':
        for i, c in enumerate(EXCONF):
            u = (t * 0.25 + i / len(EXCONF)) % 1.0; c.location = (-10 + (i * 37 % 20), 5.5 - u * 5.5, -3 + (i * 13 % 7)); c.rotation_euler = (t * 3 + i, t * 2, i)
            c.hide_render = fx.get('confetti', 1) <= 0
    elif setname == 'drawer':
        op = fx.get('drawer', 1.0); DRAWER.location = (0.0, 0.62, 0.55 * op)
        for i, d in enumerate(DUST): d.location = (-0.8 + (i * 0.17) % 1.6 + 0.05 * math.sin(t + i), 0.9 + ((t * 0.05 + i * 0.13) % 1.2), -0.2 + (i * 0.11) % 0.9)
        fl = fx.get('pages', 0.0)
        for i, p in enumerate(CAL_PAGES):
            k_ = clamp(fl * len(CAL_PAGES) - i); p.rotation_euler = (-k_ * 2.6, 0, 0); p.location = (0.9, 1.5 + k_ * 0.25, -2.95 + i * 0.004 + k_ * 0.15)
    elif setname == 'bank':
        VWHEEL.rotation_euler = (0, 0, t * 0.6 + fx.get('vault', 0) * 6.0)
        HANDS[0].parent.rotation_euler = (0, 0, -t * 0.05); HANDS[1].parent.rotation_euler = (0, 0, -t * 0.6)
        BFAN.rotation_euler = (0, t * 4.0, 0)
        st_ = fx.get('stamp', 0.0); STAMP.location = (1.2, 1.25 + 0.45 * (1 - st_), -2.0); STAMPMARK.hide_render = st_ < 0.99
        VOIDMARK.hide_render = fx.get('void', 0) <= 0
        CHECK_B.location = (-1.4 + 2.6 * fx.get('checkslide', 0), 1.232, -2.0)
    elif setname == 'pizza':
        for i, fl_ in enumerate(FLAMES): fl_.scale = (1, 0.8 + 0.4 * abs(math.sin(t * 7 + i * 1.3)), 1)
        for i, (wg, mid) in enumerate(WEDGES):
            lift = fx.get(f'w{i}', 0.0); sep = fx.get('slice', 0.0) * 0.12
            wg.location = (math.cos(mid) * (sep + lift * 1.2), lift * 0.5, math.sin(mid) * (sep + lift * 1.2))
            wg.rotation_euler = (0, 0, lift * 0.3); th = fx.get('thin', 1.0) if i == 3 else 1.0; wg.scale = (th, 1, th)
        sc = fx.get('grow', 1.0); PIZZA.scale = (sc, 1 + (sc - 1) * 0.25, sc)
        PIZZA.location = (0, 0.96 + (sc - 1) * -0.18, -0.6)
        _hide(SPACE, fx.get('space', 0) > 0)
        for o_ in PZ_SHOP: _hide(o_, fx.get('space', 0) <= 0)
        for i, s_ in enumerate(STARS): s_.scale = (0.6 + 0.4 * abs(math.sin(t * 3 + i)),) * 3
        CUTTER.location = (math.sin(t * 2) * 0.8 * fx.get('cut', 0), 1.05 + 0.4 * (1 - fx.get('cut', 0)), 0.4 - 0.6 * fx.get('cut', 0)); CUTTER.rotation_euler = (t * 8 * fx.get('cut', 0), 0, 0)

# Blender stage, part 5: key/fill light, 2D character cards (emission + alpha, billboarded to camera), camera.
# ---------------- character cards ----------------
CM = 2.25
CARD_BM = None
CARDS = []
def card_mat(i):
    m = bpy.data.materials.new(f'card{i}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeTexImage'); t.name = 'IMG'; t.interpolation = 'Linear'
    e = nt.nodes.new('ShaderNodeEmission'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(t.outputs['Color'], e.inputs[0]); e.inputs[1].default_value = 2 ** -0.45
    nt.links.new(t.outputs['Alpha'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m
def get_card(i):
    while len(CARDS) <= i:
        k = len(CARDS); bm = g_plane(CM * 0.6, CM); bmesh.ops.translate(bm, vec=(0, CM / 2 - CM * 0.025, 0), verts=bm.verts)
        o = obj(f'card{k}', bm, card_mat(k), parent=ROOT, ink=0); CARDS.append(o)
    return CARDS[i]

# ---------------- camera ----------------
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); S.collection.objects.link(cam); S.camera = cam
camd.sensor_fit = 'VERTICAL'; camd.clip_start = 0.05; camd.clip_end = 400; camd.dof.use_dof = True
def B(p): return Vector((p[0], -p[2], p[1]))


# Blender stage, part 6: the per-frame driver. Reads data/frames.json (exported from your story.js in the browser),
# shows the right set, moves the camera, places the character cards, renders, and mixes dissolves. Resumable.
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def show(o, v):
    o.hide_render = not v
    for c in o.children_recursive: c.hide_render = not v
for o_ in FXG.children_recursive: o_.hide_render = True          # FX start hidden; reveal them in animate_sets
NOCEIL = [o for o in S.objects if o.name.startswith('NOCEIL')]   # ceilings stay open so the camera can look in
CS = 1.3
IMG_CACHE = {}
def apply(f, st):
    setname = st.get('set') or st['sid']
    for k_, g_ in SETS.items(): show(g_, k_ == setname)
    for o_ in NOCEIL: o_.hide_render = True
    c_, s_, e_, col_ = SET_LOOK[setname]; bg.inputs[0].default_value = hexc(c_); bg.inputs[1].default_value = s_; sun.data.energy = e_; sun.data.color = col_
    sx = SET_X[setname]; fill.location = (sx, -9, 4); FXG.location = (sx, 0, 0)
    animate_sets(f, setname, st.get('fx', {}))
    C = st['cam']; cam.location = B(C['pos']); d = B(C['look']) - B(C['pos'])
    q = d.to_track_quat('-Z', 'Y'); q = q @ Quaternion((0, 0, 1), math.radians(C.get('roll', 0))); cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q
    camd.angle_y = math.radians(C['fov'])
    D = st.get('dof', {'focus': 6, 'cinf': 0}); camd.dof.focus_distance = D['focus']; camd.dof.aperture_fstop = 2.2 if D.get('cinf', 0) > 5 else 4.5
    used = set()
    for i, a in enumerate(st['actors']):
        o = get_card(i); show(o, True); o.location = (a['x'], a['y'], a['z']); o.scale = (a['s'] * CS,) * 3
        o.rotation_euler = (0, math.atan2(C['pos'][0] - a['x'], C['pos'][2] - a['z']), 0)
        path = os.path.join(DATA, 'cards', f"c{a['id']}.webp")
        if path not in IMG_CACHE: IMG_CACHE[path] = bpy.data.images.load(path, check_existing=True)
        o.active_material.node_tree.nodes['IMG'].image = IMG_CACHE[path]; used.add(path)
    for j in range(len(st['actors']), len(CARDS)): show(CARDS[j], False)
    return used
if DEMO:   # no browser export: a slow orbit over each example set, 3 stills each
    FRAMES = []
    for k, (name, x0) in enumerate(SET_X.items()):
        for j, u in enumerate((0.0, 0.5, 1.0)):
            a = math.radians(-25 + 50 * u)
            FRAMES.append({'f': k * 3 + j, 'sid': name, 'set': name, 'actors': [], 'dof': {'focus': 7, 'cinf': 0},
                           'cam': {'pos': [x0 + 7 * math.sin(a), 2.0, 7 * math.cos(a) - 1], 'look': [x0, 1.4, -3], 'fov': 50, 'roll': 0}})
    FR = [fr['f'] for fr in FRAMES]
import time
BYF = {fr['f']: fr for fr in FRAMES}
def render_to(p): S.render.filepath = p; bpy.ops.render.render(write_still=True)
def mix(pa, pb, w, outp):
    import numpy as np
    A = bpy.data.images.load(pa); Bi = bpy.data.images.load(pb); n = A.size[0] * A.size[1] * 4
    a = np.empty(n, np.float32); b = np.empty(n, np.float32); A.pixels.foreach_get(a); Bi.pixels.foreach_get(b)
    A.pixels.foreach_set(a * (1 - w) + b * w); A.save_render(outp, scene=S)
    bpy.data.images.remove(A); bpy.data.images.remove(Bi)
t0 = time.time(); n = 0
for f in FR:
    outp = os.path.join(OUT, f'f{f:04d}.jpg')
    if RESUME and os.path.exists(outp): continue
    fr = BYF[f]; S.frame_set(f)
    used = apply(f, fr)
    if 'blend' in fr:     # moving dissolve between shots: render both states and mix
        ta, tb = os.path.join(OUT, '_a.jpg'), os.path.join(OUT, '_b.jpg')
        render_to(ta); used |= apply(f, fr['blend']); render_to(tb); mix(ta, tb, fr['blend']['w'], outp)
    else: render_to(outp)
    for pth in list(IMG_CACHE):
        if pth not in used: bpy.data.images.remove(IMG_CACHE.pop(pth))
    n += 1
    if n % 25 == 0: print(f'frame {f}  avg {(time.time() - t0) / n:.2f} s/frame', flush=True)
print(f'done {n} frames, {(time.time() - t0) / max(n, 1):.2f} s/frame')
