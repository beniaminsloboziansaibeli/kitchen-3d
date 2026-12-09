# Randare realistă (Cycles) a bucătăriei din scena.json exportată din bucatarie.html.
# Rulare: Blender -b -P randare.py -- <view[,view..]|all> <samples> <resx> <resy> <out_dir>
import bpy, bmesh, json, math, os, sys
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
VIEWS_ARG = argv[0] if len(argv) > 0 else 'all'
SAMPLES = int(argv[1]) if len(argv) > 1 else 64
RESX = int(argv[2]) if len(argv) > 2 else 960
RESY = int(argv[3]) if len(argv) > 3 else 600
OUT = argv[4] if len(argv) > 4 else os.path.join(os.path.dirname(__file__), '..', 'randari')
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- curățare ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, 1.0)

# ---------- materiale ----------
def principled(name, color, rough=0.5, metal=0.0, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(color) if isinstance(color, str) else color
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    for k, v in kw.items(): b.inputs[k].default_value = v
    return m

PINK, GREIGE = '#C0A1A3', '#D9D3C9'
MAT = {
    'frontBase': principled('front_roz', PINK, 0.55),
    'bodyBase':  principled('corp_roz', PINK, 0.6),
    'blind':     principled('orb_roz', PINK, 0.6),
    'plinth':    principled('soclu_roz', '#AE9093', 0.6),
    'frontUp':   principled('front_greige', GREIGE, 0.55),
    'bodyUp':    principled('corp_greige', GREIGE, 0.6),
    'frontTall': principled('front_greige_col', GREIGE, 0.55),
    'bodyTall':  principled('corp_greige_col', GREIGE, 0.6),
    'handle':    principled('alama', '#CFA94F', 0.25, 1.0),
    'appl':      principled('sticla_neagra', '#0A0B0C', 0.08, 0.0, **{'Specular IOR Level': 0.35, 'Coat Weight': 0.4}),
    'dark':      principled('sticla_neagra2', '#08090A', 0.05),
    'hob':       principled('plita', '#030303', 0.12, 0.0, **{'Specular IOR Level': 0.15, 'Coat Weight': 0.1, 'Coat Roughness': 0.03}),
    'sink':      principled('chiuveta', '#3A3A3A', 0.45),
    'fridge':    principled('frigider_gri', '#8E9295', 0.32, 0.75),
    'wall':      principled('perete', '#F7F7F5', 0.9),
    'frame':     principled('toc_fereastra', '#F7F7F5', 0.4),
    'splash':    principled('faianta', '#F4F2EE', 0.18, 0.0, **{'Coat Weight': 0.3}),
}
MAT['tap'] = MAT['handle']
MAT['iarba'] = principled('iarba', '#93A472', 0.9)

# blat cuarț alb cu granulație fină
def quartz():
    m = principled('cuart_alb', '#EFEDE9', 0.2)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 900; n.inputs['Detail'].default_value = 2
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.45; r.color_ramp.elements[1].position = 0.7
    r.color_ramp.elements[0].color = srgb('#EFEDE9'); r.color_ramp.elements[1].color = srgb('#DEDAD3')
    nt.links.new(n.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    return m
MAT['top'] = quartz()

# parchet stejar deschis
def oak_floor():
    m = principled('parchet_stejar', '#C9AE8A', 0.32)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value = srgb('#CDB595'); br.inputs['Color2'].default_value = srgb('#BDA27F')
    br.inputs['Mortar'].default_value = srgb('#7E6044'); br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.0015; br.inputs['Brick Width'].default_value = 1.4; br.inputs['Row Height'].default_value = 0.18
    br.offset = 0.5; br.squash = 1.0
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 18; wv.inputs['Distortion'].default_value = 6
    wv.inputs['Detail'].default_value = 3; wv.bands_direction = 'X'
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 0.10
    nt.links.new(tc.outputs['Object'], br.inputs['Vector']); nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    nt.links.new(br.outputs['Color'], mix.inputs['A']); nt.links.new(wv.outputs['Color'], mix.inputs['B'])
    nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    return m
MAT['floor'] = oak_floor()

def glass():
    m = bpy.data.materials.new('sticla'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.0
    b.inputs['IOR'].default_value = 1.45; b.inputs['Base Color'].default_value = srgb('#F4FAFA')
    return m
MAT['glass'] = glass()

def emission(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = color; e.inputs['Strength'].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
    return m

# ---------- geometrie ----------
def to_b(v):  # three (mm, y sus) -> blender (m, z sus)
    return Vector((v[0] / 1000, -v[2] / 1000, v[1] / 1000))

def mat4(e):  # three elements (column-major)
    return Matrix(((e[0], e[4], e[8], e[12]), (e[1], e[5], e[9], e[13]), (e[2], e[6], e[10], e[14]), (e[3], e[7], e[11], e[15])))

BEVEL_ROLES = {'frontBase','bodyBase','blind','plinth','frontUp','bodyUp','frontTall','bodyTall','handle','top','appl','fridge','sink'}
data = json.load(open(os.path.join(HERE, 'scena.json')))
col = bpy.data.collections.new('Bucatarie'); scene.collection.children.link(col)

END_Z, NEW_END = 2230, 2188
for it in data:
    m = it['m']; p = it['p']
    if it['t'] != 'BoxGeometry' or it['g'] not in ('left', 'upLeft') or abs(m[0]-1) > 1e-6 or abs(m[10]-1) > 1e-6: continue
    z0, z1 = m[14] - p['depth'] / 2, m[14] + p['depth'] / 2
    if abs(z1 - END_Z) < 3:
        if z0 >= 2165: z0 = 2170           # panou de capăt: 18 mm
        z1 = NEW_END
        p['depth'] = z1 - z0; m[14] = (z0 + z1) / 2
for it in data:
    p = it['p']
    if it['role'] == 'frame' and it['t'] == 'BoxGeometry' and round(p['depth']) == 150 and round(p['height']) == 20:
        it['role'] = 'top'                 # pervaz în culoarea blatului
data = [it for it in data if it['role'] != 'floor' and it['g'] != 'rightWall']   # pardoseala se face mai jos, dintr-o bucată
for i, it in enumerate(data):
    M4 = mat4(it['m']); p = it['p']
    bm = bmesh.new()
    if it['t'] == 'BoxGeometry':
        w, h, d = p['width'] / 2, p['height'] / 2, p['depth'] / 2
        vs = [bm.verts.new(to_b(M4 @ Vector((x, y, z)))) for x in (-w, w) for y in (-h, h) for z in (-d, d)]
        for f in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)):
            bm.faces.new([vs[k] for k in f])
        role = it['role']
    else:
        seg = 32; rt, rb, hh = p['radiusTop'], p['radiusBottom'], p['height'] / 2
        top = [bm.verts.new(to_b(M4 @ Vector((rt*math.cos(a), hh, rt*math.sin(a))))) for a in [2*math.pi*k/seg for k in range(seg)]]
        bot = [bm.verts.new(to_b(M4 @ Vector((rb*math.cos(a), -hh, rb*math.sin(a))))) for a in [2*math.pi*k/seg for k in range(seg)]]
        bm.faces.new(top); bm.faces.new(bot[::-1])
        for k in range(seg): bm.faces.new((top[k], top[(k+1)%seg], bot[(k+1)%seg], bot[k]))
        role = 'tap' if it['role'] == 'sink' else it['role']
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f'{it["g"]}_{role}_{i}'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(me.name, me); col.objects.link(ob)
    me.materials.append(MAT.get(role, MAT['wall']))
    if role in BEVEL_ROLES:
        bv = ob.modifiers.new('bevel', 'BEVEL'); bv.width = 0.0012 if role == 'handle' else 0.0018; bv.segments = 2; bv.limit_method = 'ANGLE'
    if it['t'] != 'BoxGeometry':
        for pl in me.polygons: pl.use_smooth = True
    if role == 'glass':
        ob.visible_shadow = False

def add_box(name, x0, x1, y0, y1, z0, z1, mat, shadow=True):
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    for f in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)): bm.faces.new([vs[k] for k in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); me.materials.append(mat)
    ob.visible_shadow = shadow
    return ob

# tavan + perete din față (camera e în interior); coordonate blender (m)
add_box('tavan', -0.1, 5.27, -6.0, 0.1, 2.6, 2.7, MAT['wall'])
add_box('pardoseala', -0.1, 5.27, -6.0, 0.1, -0.02, 0.0, MAT['floor'])
add_box('perete_st_ext', -0.1, 0.0, -6.0, -3.0, 0, 2.6, MAT['wall'])
# perete dreapta cu fereastră mare (orientativ): y -1.15…-2.75, parapet 0.85, sus 2.25
WX0, WX1 = 5.17, 5.42; FY0, FY1, FZ0, FZ1 = -2.75, -1.15, 0.85, 2.25
add_box('perete_dr_a', WX0, WX1, -6.0, FY0, 0, 2.6, MAT['wall'])
add_box('perete_dr_b', WX0, WX1, FY1, 0.1, 0, 2.6, MAT['wall'])
add_box('perete_dr_jos', WX0, WX1, FY0, FY1, 0, FZ0, MAT['wall'])
add_box('perete_dr_sus', WX0, WX1, FY0, FY1, FZ1, 2.6, MAT['wall'])
FR = MAT['frame']; FX0, FX1 = 5.25, 5.33
add_box('toc_dr_j', FX0, FX1, FY0, FY1, FZ0, FZ0 + 0.06, FR); add_box('toc_dr_s', FX0, FX1, FY0, FY1, FZ1 - 0.06, FZ1, FR)
add_box('toc_dr_1', FX0, FX1, FY0, FY0 + 0.06, FZ0 + 0.06, FZ1 - 0.06, FR); add_box('toc_dr_2', FX0, FX1, FY1 - 0.06, FY1, FZ0 + 0.06, FZ1 - 0.06, FR)
add_box('toc_dr_m', FX0, FX1, -1.98, -1.92, FZ0 + 0.06, FZ1 - 0.06, FR)
gl = add_box('geam_dr', 5.288, 5.292, FY0 + 0.06, FY1 - 0.06, FZ0 + 0.06, FZ1 - 0.06, MAT['glass'], False)
add_box('pervaz_dr', 5.02, 5.25, FY0 - 0.02, FY1 + 0.02, FZ0 - 0.02, FZ0, MAT['top'])
add_box('teren_dr', 5.6, 60, -60, 0.3, -1.2, -1.0, MAT['iarba'])
add_box('perete_spate', -0.1, 5.27, -6.1, -6.0, 0, 2.6, MAT['wall'])
# exterior: teren + gard viu în depărtare, ca fereastra să nu dea în ceață
add_box('teren', -40, 45, 0.3, 60, -1.2, -1.0, MAT['iarba'])
# ---------- decor discret pe blat ----------
CER = principled('ceramica_alba', '#F2F0EB', 0.25, 0.0, **{'Coat Weight': 0.3})
WOOD = principled('lemn_stejar', '#8A6844', 0.5)
def cyl(name, x, y, z0, r, h, mat, seg=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=h, location=(x, y, z0 + h / 2))
    o = bpy.context.active_object; o.data.materials.append(mat)
    bv = o.modifiers.new('bevel', 'BEVEL'); bv.width = min(0.004, r / 4); bv.segments = 3; bv.limit_method = 'ANGLE'
    bpy.ops.object.shade_smooth(); return o
TOP = 0.900
# borcane albe cu capac de lemn, în colț pe piciorul stâng
for k, (y, r, h) in enumerate(((-0.80, 0.055, 0.20), (-0.93, 0.055, 0.16), (-1.05, 0.055, 0.12))):
    cyl(f'borcan_{k}', 0.16, y, TOP, r, h, CER); cyl(f'capac_{k}', 0.16, y, TOP + h, r + 0.002, 0.018, WOOD)
# tocător de lemn rezemat de faianță
board = add_box('tocator', 0.0, 0.016, -1.55, -1.20, 0.0, 0.44, WOOD)
board.location = (0.045, 0, TOP); board.rotation_euler = (0, math.radians(-8), 0)
bb = board.modifiers.new('bevel', 'BEVEL'); bb.width = 0.004; bb.segments = 3
# bol cu fructe lângă colț
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.13, location=(0.86, -0.32, TOP + 0.13))
bowl = bpy.context.active_object; bowl.scale.z = 0.55; bowl.location.z = TOP + 0.13 * 0.55
bm = bowl.modifiers.new('cut', 'BOOLEAN'); cutter = add_box('cutter', 0.6, 1.1, -0.6, 0.0, TOP + 0.13 * 0.55, TOP + 0.4, CER); bm.object = cutter; cutter.hide_render = True
sol = bowl.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.006
bowl.data.materials.append(CER); bpy.ops.object.shade_smooth()
for k, (dx, dy, dz, r, c) in enumerate(((-0.03, 0.02, 0.05, 0.04, '#E8891C'), (0.035, -0.01, 0.05, 0.04, '#E58A1F'), (0.0, -0.045, 0.06, 0.038, '#E4C33A'), (0.01, 0.04, 0.095, 0.036, '#7FA236'))):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r, location=(0.86 + dx, -0.32 + dy, TOP + dz))
    f = bpy.context.active_object; f.data.materials.append(principled(f'fruct_{k}', c, 0.45)); bpy.ops.object.shade_smooth()

# zone plită
for cx, cz, r in ((1260,190,95),(1540,190,80),(1260,440,80),(1540,440,95)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r/1000, minor_radius=0.0007, location=(cx/1000, -cz/1000, 0.9062))
    t = bpy.context.active_object; t.data.materials.append(principled('zona_plita', '#6E6E6E', 0.4)); bpy.context.collection.objects.unlink(t) if t.name in bpy.context.collection.objects else None; col.objects.link(t) if t.name not in col.objects else None

# ---------- lumini ----------
LED = (1.0, 0.72, 0.45, 1.0)          # ~3000 K
led_mat = emission('led', LED, 6.0)
def area(name, loc, sx, sy, power, color=(1, 1, 1), rot=(0, 0, 0), portal=False):
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'RECTANGLE'; L.size = sx; L.size_y = sy; L.energy = power; L.color = color[:3]
    if portal: L.cycles.is_portal = True
    o = bpy.data.objects.new(name, L); o.location = loc; o.rotation_euler = rot; col.objects.link(o); return o

# LED sub suspendate (perete lung x 0.37–1.70; perete stâng y -0.37…-2.17), la 3 cm de fața corpurilor
UPB = 1.5 - 0.004
area('led_lung', (1.035, -0.30, UPB), 1.33, 0.012, 45, LED)
area('led_stang', (0.30, -1.27, UPB), 0.012, 1.80, 60, LED)
add_box('profil_led_lung', 0.37, 1.70, -0.31, -0.29, UPB - 0.002, UPB + 0.003, led_mat, False)
add_box('profil_led_stang', 0.29, 0.31, -2.17, -0.37, UPB - 0.002, UPB + 0.003, led_mat, False)
led_vit = emission('led_vitrina', LED, 8.0)
add_box('led_vitrina_st', 3.418, 3.424, -0.572, -0.562, 0.12, 2.38, led_vit, False)
add_box('led_vitrina_dr', 3.676, 3.682, -0.572, -0.562, 0.12, 2.38, led_vit, False)
area('led_vit_st', (3.4246, -0.567, 1.25), 2.26, 0.010, 18, LED, rot=(0, math.radians(-90), 0))
area('led_vit_dr', (3.674, -0.567, 1.25), 2.26, 0.010, 18, LED, rot=(0, math.radians(90), 0))
# plafoniere (lumină caldă, moale)
# lumină de umplere moale din spatele camerei (ca o a doua fereastră / ușă de balcon)
area('umplere', (2.6, -5.95, 1.4), 4.0, 2.0, 260, (0.97, 0.98, 1.0), rot=(math.radians(90), 0, 0))
# portal la fereastră (x 1.84–3.27, z 1.0–2.2)
area('portal', (2.555, 0.26, 1.6), 1.43, 1.2, 1, rot=(math.radians(-90), 0, 0), portal=True)
area('portal_dr', (5.43, -1.95, 1.55), 1.4, 1.6, 1, rot=(0, math.radians(90), 0), portal=True)

# soare + cer
sun = bpy.data.lights.new('soare', 'SUN'); sun.energy = 6.0; sun.angle = math.radians(1.5); sun.color = (1.0, 0.94, 0.86)
so = bpy.data.objects.new('soare', sun); col.objects.link(so)
so.rotation_euler = Vector((-0.35, -0.75, -0.55)).normalized().to_track_quat('-Z', 'Y').to_euler()
world = bpy.data.worlds.new('cer'); scene.world = world; world.use_nodes = True
wn = world.node_tree; bg = wn.nodes['Background']
sky = wn.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = math.radians(32); sky.sun_rotation = math.radians(200)
sky.sun_disc = False
wn.links.new(sky.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.8

# ---------- camere ----------
def camera(name, pos, target, lens):
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_width = 36
    o = bpy.data.objects.new(name, c); col.objects.link(o)
    o.location = pos; d = Vector(target) - Vector(pos)
    yaw = math.atan2(-d.x, d.y); pitch = math.atan2(d.z, Vector((d.x, d.y)).length)
    # verticale drepte: cameră orizontală + shift (ca un obiectiv tilt-shift)
    o.rotation_euler = (math.radians(90), 0, yaw)
    c.sensor_fit = 'HORIZONTAL'
    c.shift_y = lens * math.tan(pitch) / 36 * (RESX / max(RESX, RESY))
    return o

CAMS = {
    'ansamblu': ((4.55, -4.6, 1.6), (1.7, -0.6, 1.2), 21),
    'coloane':  ((1.9, -3.9, 1.5), (4.0, -0.3, 1.2), 24),
    'detaliu':  ((2.75, -2.55, 1.45), (0.9, -0.3, 1.2), 24),
}

# ---------- randare ----------
scene.render.engine = 'CYCLES'
cy = scene.cycles
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'; prefs.get_devices()
    gpus = [d for d in prefs.devices if d.type == 'METAL']
    for d in prefs.devices: d.use = d.type == 'METAL'
    cy.device = 'GPU' if gpus else 'CPU'
    print('DEVICE', cy.device, [d.name for d in gpus])
except Exception as e:
    print('GPU indisponibil:', e); cy.device = 'CPU'
cy.samples = SAMPLES; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 10; cy.diffuse_bounces = 5; cy.glossy_bounces = 4; cy.transmission_bounces = 8
cy.sample_clamp_indirect = 8.0; cy.caustics_reflective = False; cy.caustics_refractive = False
scene.render.resolution_x = RESX; scene.render.resolution_y = RESY; scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Base Contrast'
scene.view_settings.exposure = float(os.environ.get('EXPO', '-0.15'))
scene.render.image_settings.file_format = 'PNG'

os.makedirs(OUT, exist_ok=True)
names = list(CAMS) if VIEWS_ARG == 'all' else VIEWS_ARG.split(',')
for n in names:
    pos, tgt, lens = CAMS[n]
    scene.camera = camera('cam_' + n, pos, tgt, lens)
    scene.render.filepath = os.path.join(OUT, f'randare-{n}.png')
    bpy.ops.render.render(write_still=True)
    print('SAVED', scene.render.filepath)
if os.environ.get('SAVE_BLEND'):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'bucatarie.blend'))
