"""The mascot made of the official TT Saint Jory mark. blender -b --factory-startup -P bonhomme.py -- OUT WIDTH SAMPLES POSE,POSE
logo.svg is the traced official mark; 500 of its pixels make one unit."""
import bpy, bmesh, sys, math, re
import numpy as np
from mathutils import Vector as V, Matrix as M
A = sys.argv[sys.argv.index('--')+1:]; OUT, W, SPP, POSES = A[0], int(A[1]), int(A[2]), A[3].split(',')
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection
pi, sin, cos = math.pi, math.sin, math.cos
LEG = .62
def P(x, y, d=0.): return V(((x-1060)/500, d, (1540-y)/500+LEG))
def rgb(h):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]; return tuple(x/12.92 if x < .04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(name, h, rough=.35, emit=0., coat=.4):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = rgb(h); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12
    if emit: b.inputs['Emission Color'].default_value = rgb(h); b.inputs['Emission Strength'].default_value = emit
    return m
def obj(name, data, m=None):
    o = bpy.data.objects.new(name, data); COL.objects.link(o)
    if m: data.materials.append(m)
    return o
def ball(r, m, loc, scale=(1, 1, 1), half=False, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=r); o = bpy.context.object
    if half:
        b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[x for x in b.verts if x.co.z < -1e-4], context='VERTS'); b.to_mesh(o.data)
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(m); o.location = loc; o.scale = scale; o.rotation_euler = rot; return o
def tube(pts, r, m, taper=None):
    c = bpy.data.curves.new('tube', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 8; c.use_fill_caps = True
    s = c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_smooth = True
    for i, (p, q) in enumerate(zip(s.points, pts)): p.co = (*q, 1); p.radius = 1 if not taper else taper(i/(len(pts)-1))
    return obj('tube', c, m)
def bow(a, b, c, n=28): return [a*(1-u)**2+b*2*u*(1-u)+c*u*u for u in [i/(n-1) for i in range(n)]]

# ---------- the mark
paths = [(f, [tuple(map(float, q.split(','))) for q in re.findall(r'[\d.]+,[\d.]+', d)]) for f, d in re.findall(r'<path fill="(#\w+)" d="([^"]+)"', open('logo.svg').read())]
trail, body, shade, groove = [paths[0][1], paths[1][1]], paths[2][1], [paths[3][1], paths[4][1]], paths[5][1]
def fair(p, step=7., sig=2.6, corners=True):
    """Even spacing, then a light smoothing that leaves the true corners alone."""
    q = np.array(p+[p[0]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = int(s[-1]/step); u = np.linspace(0, s[-1], n, endpoint=False)
    x = np.c_[np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])]
    k = 7; a = x-np.roll(x, k, 0); b = np.roll(x, -k, 0)-x; turn = np.abs(np.arctan2(a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0], (a*b).sum(1)))
    w = np.exp(-.5*(np.arange(-12, 13)/sig)**2); w /= w.sum(); y = sum(wi*np.roll(x, -i, 0) for wi, i in zip(w, range(-12, 13)))
    c = np.clip((np.maximum.reduce([np.roll(turn, i) for i in range(-3, 4)])-.75)/.35, 0, 1)[:, None]; return x*c+y*(1-c) if corners else y
def slab(p, h):
    b = bmesh.new(); f = b.faces.new([b.verts.new((x/500, -y/500, -h)) for x, y in p]); r = bmesh.ops.extrude_face_region(b, geom=[f])
    bmesh.ops.translate(b, verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, 2*h)); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bpy.data.meshes.new('slab'); b.to_mesh(me); return obj('slab', me)
a, g = slab(fair(body), 1), slab(fair(groove), 2); md = a.modifiers.new('b', 'BOOLEAN'); md.object = g; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
ev = a.evaluated_get(bpy.context.evaluated_depsgraph_get()); b = bmesh.new(); b.from_mesh(ev.to_mesh())
top = {f for f in b.faces if f.normal.z > .9 and f.calc_center_median().z > .9}; nx = {}
for f in top:
    for l in f.loops:
        if not any(o in top for o in l.edge.link_faces if o is not f): nx[l.vert.index] = l.link_loop_next.vert.index
b.verts.ensure_lookup_table(); loops = []
while nx:
    i, q = next(iter(nx)), []
    while i in nx: q.append(tuple(b.verts[i].co.xy*500)); i = nx.pop(i)
    if len(q) > 60: loops.append([(x, -y) for x, y in q])
print('pieces', [len(l) for l in loops])
for o in (a, g): bpy.data.objects.remove(o)
# colour of the mark: its gradient and its two dark folds, painted on a picture laid over the front
TW, TH = 2244//2, 1736//2
def fill(p):
    m = np.zeros((TH, TW), bool); q = np.array(p)/2; yy, xx = np.mgrid[:TH, :TW]
    for (x0, y0), (x1, y1) in zip(q, np.roll(q, -1, 0)):
        if y0 != y1: m ^= ((yy < y0) != (yy < y1)) & (xx < (x1-x0)*(yy-y0)/(y1-y0)+x0)
    return m.astype(float)
def blur(m, s):
    w = np.exp(-.5*(np.arange(-3*s, 3*s+1)/s)**2); w /= w.sum()
    return np.apply_along_axis(np.convolve, 0, np.apply_along_axis(np.convolve, 1, m, w, 'same'), w, 'same')
inside = fill(body); dark = np.clip(sum(fill(p) for p in shade), 0, 1)*inside
near = blur(dark, 9)/np.maximum(blur(inside, 9), 1e-4); dark = blur(np.where(inside > .5, dark, near > .5), 1)
yy, xx = np.mgrid[:TH, :TW]; k = np.clip(.5+.55*(np.sin(xx/TW*5.1+.3)*.5-(yy/TH-.45)), 0, 1)[..., None]
lo, hi, dk = [np.array(rgb(h)[:3]) for h in ('C10667', 'E22289', '97084F')]
px = np.ones((TH, TW, 4), np.float32); px[..., :3] = (lo*(1-k)+hi*k)*(1-dark[..., None])+dk*dark[..., None]
im = bpy.data.images.new('mark', TW, TH, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(px[::-1].ravel()); im.update(); im.pack()
PINK = mat('pink', 'D41479', .33); nt = PINK.node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im; tx.extension = 'EXTEND'; mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
mp.inputs['Scale'].default_value = (500/2244, 500/1736, 1); mp.inputs['Location'].default_value = (0, 1, 0)
nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], tx.inputs[0]); nt.links.new(tx.outputs[0], next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'])
FLAT, WHITE, BLACK, GLOVE = mat('flat', 'D41479', .35), mat('white', 'FFFFFF', .12, 0, 1), mat('black', '0A0A0A', .1, 0, 1), mat('glove', 'FFFFFF', .5)
def inset(p, d):
    """The outline moved inwards by `d`, without the knots that sharp tips make; the round bevel then gives `d` back."""
    x = np.array(p); t = np.roll(x, -1, 0)-np.roll(x, 1, 0); n = np.c_[-t[:, 1], t[:, 0]]/np.maximum(np.hypot(*t.T), 1e-6)[:, None]
    area2 = (x[:, 0]*np.roll(x[:, 1], -1)-np.roll(x[:, 0], -1)*x[:, 1]).sum(); y = x+n*d*(1 if area2 > 0 else -1)
    a, e = x, np.roll(x, -1, 0)-x; k = np.clip((((y[:, None]-a)*e).sum(2))/np.maximum((e*e).sum(1), 1e-9), 0, 1)
    far = np.hypot(*np.moveaxis(y[:, None]-a-k[..., None]*e, 2, 0)).min(1); z = y[far > .97*d]; z = np.array(fair([tuple(q) for q in z], min(5, d), 2, False))
    return [tuple(q) for q in (z if area2 > 0 else z[::-1])]
def relief(ps, deep, bev, m):
    c = bpy.data.curves.new('mark', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = deep-bev; c.bevel_depth = bev; c.bevel_resolution = 8
    for p in [inset(list(map(tuple, p)), bev*500) for p in ps]:
        s = c.splines.new('POLY'); s.points.add(len(p)-1); s.use_cyclic_u = True; s.use_smooth = True
        for q, (x, y) in zip(s.points, p): q.co = (x/500, -y/500, 0, 1)
    o = obj('mark', c, m); o.location = P(0, 0); o.rotation_euler = (pi/2, 0, 0); return o
D = .25
relief([fair(l, 6, 2.2) for l in loops], D, .085, PINK)
relief([fair(body, 7)], D*.45, .02, BLACK).scale = (1, 1, 1)   # the black line of the mark, at the bottom of the groove
TR = relief([fair(t, 5, 1.2) for t in trail], .07, .018, mat('trail', 'D41479', .4, .35))

# ---------- face, limbs, racket
RED, WOOD, RUB = mat('red', 'D41479', .55, 0, .1), mat('wood', 'D9A566', .5), mat('rub', '0A0A0A', .6, 0, .1)
def eye(c, r, look, lid=.12, tilt=0, low=0):
    ball(r, WHITE, c, (1, .8, 1)); d = V((look[0], -1, look[1])).normalized(); q = V((1, .8, 1)); ball(r*.52, BLACK, c+d*q*r*.58, (1, .8, 1)); g = (d+V((.16, 0, .24))).normalized(); ball(r*.13, mat('g', 'FFFFFF', .2, 2), c+g*q*r*1.07)
    ball(r*1.13, FLAT, c, (1, .86, 1), True, (math.radians(-95+185*lid), tilt, 0))
def grin(c, w, h, tongue=True):
    """An open smile: a dark half moon with a white row of teeth and a tongue."""
    n = 40; out = [(w*cos(pi*i/n), -h*sin(pi*i/n)) for i in range(n+1)]; up = [(-w+2*w*i/n, -.10*h*4*(i/n)*(1-i/n)*1.6) for i in range(1, n)]
    def plate(p, m, y, e):
        cu = bpy.data.curves.new('grin', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = .012; cu.bevel_depth = .012; s = cu.splines.new('POLY'); s.points.add(len(p)-1); s.use_cyclic_u = True
        for q, (x, z) in zip(s.points, p): q.co = (x, z, 0, 1)
        o = obj('grin', cu, m); o.location = c+V((0, y, 0)); o.rotation_euler = (pi/2, .10, 0)
    plate(out+up, mat('mouth', '2A0418', .4), 0, 0)
    plate([(x*.86, z) for x, z in [(w*cos(a), -h*.30*abs(sin(a))**.5-.15*h*(1-(cos(a))**2)) for a in [pi*i/n for i in range(n+1)]]]+[(x*.86, z-.01) for x, z in up], mat('teeth', 'FFFFFF', .3), -.012, 0)
def arm(a, h, bend, r=.085):
    tube(bow(a, (a+h)/2+bend, h), r, FLAT); d = (h-(a+h)/2-bend).normalized()
    c = h-d*.13; tube([c-d*.055, c+d*.055], .125, GLOVE)   # sweatband
    return d
def hand(h, grip=None):
    ball(.175, GLOVE, h)
    if grip: [ball(.07, GLOVE, h+grip*(.11*(i-1))+V((.03, -.15, 0))) for i in range(3)]
def leg(a, f, bend, out):
    tube(bow(a, (a+f)/2+bend, f+V((0, 0, .10))), .095, FLAT); tube([f+V((0, -.01, .15)), f+V((0, 0, .29))], .15, GLOVE)
    o = ball(.21, BLACK, f+V((out*.06, -.10, .03)), (1.0, 1.45, .62)); ball(.215, GLOVE, f+V((out*.06, -.10, -.045)), (1.05, 1.5, .36)); tube([f+V((out*.06-.13, -.22, .13)), f+V((out*.06+.13, -.22, .13))], .022, FLAT)
def racket(h, up, face, k=1.):
    """A table tennis racket held at `h`; `up` from the handle to the blade, `face` the normal of the red side."""
    up = up.normalized(); face = (face-up*face.dot(up)).normalized(); m = M((up.cross(face), up, face)).transposed().to_4x4(); m.translation = h
    n = 72; r = .44*k; cy = .68*k; e = [(r*.95*sin(t), cy-r*cos(t)) for t in [.36+(2*pi-.72)*i/n for i in range(n+1)]]; w = .075*k
    blade = e+[(-w, .19*k), (-w, -.22*k), (w, -.22*k), (w, .19*k)]
    rub = [(x*.965, y) for x, y in e if y > .315*k]
    for p, th, off, mt in ((blade, .022, 0, WOOD), (rub, .014, .034, RED), (rub, .014, -.034, RUB)):
        cu = bpy.data.curves.new('rk', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = th; cu.bevel_depth = .006; s = cu.splines.new('POLY'); s.points.add(len(p)-1); s.use_cyclic_u = True
        for q, (x, y) in zip(s.points, p): q.co = (x, y, 0, 1)
        o = obj('rk', cu, mt); o.matrix_world = m @ M.Translation((0, 0, off))
    tube([m @ V((0, -.24*k, 0)), m @ V((0, .12*k, 0))], .075*k, BLACK)
    return m

# ---------- a night studio: he stands on a table, the net behind him
TOP, LINE = mat('top', '14101A', .42, 0, .3), mat('line', 'FFFFFF', .5)
def box(x0, x1, y0, y1, z0, z1, m, bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); o = bpy.context.object; o.scale = (x1-x0, y1-y0, z1-z0); o.data.materials.append(m); return o
box(-30, 30, -12, 40, -.2, 0, TOP); box(-.05, .05, -12, 40, 0, .003, LINE)
NY = 3.2; box(-30, 30, NY-.02, NY+.02, 1.12, 1.25, LINE)
net = mat('net', '3A3340', .8, 0, 0)
for i in range(-60, 61): box(i*.13-.008, i*.13+.008, NY-.006, NY+.006, 0, 1.15, net)
for i in range(1, 9): box(-8, 8, NY-.006, NY+.006, i*.13-.008, i*.13+.008, net)
box(-40, 40, 14, 14.2, -1, 40, mat('wall', '0A0A0A', .9, 0, 0))
def area(loc, aim, size, w, h):
    l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = w; l.color = rgb(h)[:3]; l.specular_factor = .3; o = obj('l', l); o.location = loc; o.rotation_euler = (V(aim)-V(loc)).to_track_quat('-Z', 'Y').to_euler()
area((-4, -7, 7), (0, 0, 2), 3.5, 620, 'FFF4EA'); area((5, -6, 3), (0, 0, 2), 4, 190, 'FFD9EC'); area((-4.5, 4, 5), (0, 0, 2), 2, 520, 'FFFFFF'); area((5, 4, 4.5), (0, 0, 2), 2, 560, 'FF5AAE')
area((0, 9, 1.5), (0, 14, 3.5), 4, 3800, 'D41479')
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = rgb('C98BB0'); w.node_tree.nodes['Background'].inputs[1].default_value = .22
CAM = obj('cam', bpy.data.cameras.new('cam')); S.camera = CAM; CAM.data.sensor_fit = 'HORIZONTAL'; CAM.data.lens = 64; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 1.2
r = S.render; r.engine = 'BLENDER_EEVEE'; r.resolution_x = W; r.resolution_y = W; S.eevee.taa_render_samples = SPP; S.eevee.use_raytracing = True; S.eevee.use_shadows = True
S.view_settings.view_transform = 'Standard'; S.view_settings.exposure = .1
keep = set(bpy.data.objects)
F = -D-.02
for pose in POSES:
    for o in set(bpy.data.objects)-keep: bpy.data.objects.remove(o)
    look = (.55, .12); LID = .33; TR.hide_render = False; BALL = P(2064, 468)
    sL, sR = P(560, 850), P(1560, 1090)
    if pose == 'logo':     # the official mark as it is, ball and trail in their true places
        hR = P(1900, 1190, -.25); hL = P(330, 1010, -.35); bL, bR = V((-.22, -.1, .20)), V((.10, -.1, -.28))
    if pose == 'jongle':
        look = (.75, .55); LID = .1; TR.hide_render = True; BALL = P(2010, 250, -.3); hR = P(1830, 1010, -.45); hL = P(300, 560, -.3); bL, bR = V((-.25, -.1, -.22)), V((.16, -.1, -.28))
    eye(P(1010, 512, -.10), .315, look, LID, -.10); eye(P(1345, 568, -.12), .345, look, LID, .10)
    grin(P(1262, 850, F), .33, .29)
    dR = arm(sR, hR, bR); dL = arm(sL, hL, bL)
    if pose == 'logo': u = V((.62, -.1, 1)); racket(hR, u, V((-.35, -1, .1))); hand(hR, u.normalized())
    else: u = V((1, -.28, .10)); racket(hR, u, V((-.15, -.55, 1))); hand(hR, u.normalized())
    hand(hL); [ball(.066, GLOVE, hL+V((.15*sin(a), -.02, .17*cos(a)))) for a in (-.75, -.1, .55)]
    leg(P(900, 1500), V((-.50, -.05, .10)), V((-.10, -.1, 0)), -1); leg(P(1230, 1450), V((.52, -.05, .10)), V((.10, -.1, 0)), 1)
    ball(.28 if pose == 'logo' else .2, WHITE, BALL)
    aim = V((.34, 0, 1.92)); eye_ = V((-.9, -10.6, 2.3)); CAM.location = eye_; CAM.rotation_euler = (aim-eye_).to_track_quat('-Z', 'Y').to_euler(); CAM.data.dof.focus_distance = (aim-eye_).length-.3
    r.filepath = f'{OUT}/{pose}.png'; bpy.ops.render.render(write_still=True)
