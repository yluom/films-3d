"""Version 3: seen from the receiver's place, a long fast chopped serve; the ball comes at us, time slows, the camera slides round it and reads the wish on its side.
blender -b --factory-startup -P film.py -- OUT WIDTH SAMPLES FROM-TO (or 10,50,90) ; 30 fps, 177 pictures. SAMPLES is shared between the moments of one exposure."""
exec(open('variantes.py').read().split("for v_ in POSES:")[0])
FR = list(range(*[int(q)+i for i, q in enumerate(A[3].split('-'))])) if '-' in A[3] else [int(q) for q in POSES]
import random
# ---------- faster helpers: same shapes, kept between pictures
_mat, _mem, _sph = mat, {}, {}
def mat(name, *a, **k):
    if (name, a) not in _mem: _mem[name, a] = _mat(name, *a, **k)
    return _mem[name, a]
_ball = ball
def ball(r_, m, loc, scale=(1, 1, 1), half=False, rot=(0, 0, 0)):
    k = (round(r_, 4), m.name, half)
    if k not in _sph: o = _ball(r_, m, (0, 0, 0), half=half); _sph[k] = o.data; _sph[k].use_fake_user = True; bpy.data.objects.remove(o)
    o = bpy.data.objects.new('s', _sph[k]); COL.objects.link(o); o.location = loc; o.scale = scale; o.rotation_euler = rot; return o
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ss(x): x = clamp(x); return x*x*(3-2*x)
def K(t, *k):
    """Keys (time, value or vector) joined by smooth steps."""
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t < b: return x+(y-x)*ss((t-a)/(b-a))
    return k[-1][1]
def ring(t, f=20., d=6.): return 0. if t <= 0 else math.exp(-d*t)*sin(f*t)
def jelly(t, f=16., d=8.): return 0. if t <= 0 else 1-math.exp(-d*t)*cos(f*t)
# ---------- what stays: the mark, its trail, the ball, the wish, the paper
before = set(bpy.data.objects); gloss = skin('gloss', .28, .6)
relief([fair(l, 6, 2.2) for l in loops], .25, .085, gloss); relief([inset(fair(body, 7), 9)], .25*.45, .01, BLACK); MARK = list(set(bpy.data.objects)-before)
TRAIL = relief([fair(t, 5, 1.2) for t in trail], .05, .008, mat('tr', 'D41479', .4, .25)); TRAIL.location = P(0, 0, -.35)

RB = .22
def printed():
    """White celluloid with the print on the front, and the mark alone on the back."""
    m = mat('printed', 'FFFFFF', .42, 0, .25); n = m.node_tree; b = next(k for k in n.nodes if k.type == 'BSDF_PRINCIPLED'); N = lambda k: n.nodes.new('ShaderNode'+k); L_ = n.links.new
    s, c = N('SeparateXYZ'), N('TexCoord'); L_(c.outputs['Object'], s.inputs[0]); last = None
    def lin(o, a, c_): q = N('Math'); q.operation = 'MULTIPLY_ADD'; L_(s.outputs[o], q.inputs[0]); q.inputs[1].default_value = a; q.inputs[2].default_value = c_; return q.outputs[0]
    fr = N('Math'); fr.operation = 'LESS_THAN'; L_(s.outputs['Y'], fr.inputs[0]); fr.inputs[1].default_value = 0; bk = N('Math'); bk.operation = 'SUBTRACT'; bk.inputs[0].default_value = 1; L_(fr.outputs[0], bk.inputs[1])
    e1 = bpy.data.images.load(os.path.abspath('etiquette.png')); wide = 1.25*RB; tall = wide*TH/TW
    for img, su, sv, mask in ((e1, .5/RB, .5/RB, fr), (ONWHITE, -1/wide, 1/tall, bk)):
        v = N('CombineXYZ'); L_(lin('X', su, .5), v.inputs[0]); L_(lin('Z', sv, .5), v.inputs[1]); t = N('TexImage'); t.image = img; t.extension = 'CLIP'; t.interpolation = 'Cubic'; L_(v.outputs[0], t.inputs[0])
        k = N('Math'); k.operation = 'MULTIPLY'; L_(t.outputs['Alpha'], k.inputs[0]); L_(mask.outputs[0], k.inputs[1]); x = N('Mix'); x.data_type = 'RGBA'; cs = [i for i in x.inputs if i.type == 'RGBA']; L_(k.outputs[0], x.inputs[0]); L_(t.outputs['Color'], cs[1])
        if last: L_(last, cs[0])
        else: cs[0].default_value = (1, 1, 1, 1)
        last = next(i for i in x.outputs if i.type == 'RGBA')
    L_(last, b.inputs['Base Color']); L_(last, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .30; return m
bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=96, radius=RB); BALL = bpy.context.object; BALL.data.materials.append(printed())
for p in BALL.data.polygons: p.use_smooth = True
TRAIL.hide_render = True
# ---------- the hall: a whole table, its real proportions, lower than a real one so that the mark stays in sight behind it
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.data.materials and o.data.materials[0] in (TOP, LINE, net): bpy.data.objects.remove(o)
Y0, LONG, WIDE, TZ = -1.15, 9.0, 5.0, .95; Y1 = Y0-LONG; YN = Y0-LONG/2; NZ = TZ+.50
box(-40, 40, -40, 40, -.2, 0, mat('floor', '4A0A2C', .5, 0, .1))
tb = mat('table', '17131D', .38, 0, .3); box(-WIDE/2, WIDE/2, Y1, Y0, TZ-.10, TZ, tb); box(-WIDE/2+.06, WIDE/2-.06, Y1+.06, Y0-.06, TZ-.30, TZ-.10, mat('apron', 'D41479', .4))
e_ = .07
for q in ((-WIDE/2, WIDE/2, Y0-e_, Y0), (-WIDE/2, WIDE/2, Y1, Y1+e_), (-WIDE/2, -WIDE/2+e_, Y1, Y0), (WIDE/2-e_, WIDE/2, Y1, Y0), (-.018, .018, Y1, Y0)): box(*q, TZ, TZ+.004, LINE)
for x in (-1.9, 1.9):
    for y in (Y0-1, Y1+1): box(x-.09, x+.09, y-.09, y+.09, 0, TZ-.2, BLACK)
nx_ = WIDE/2+.25; box(-nx_, nx_, YN-.015, YN+.015, NZ-.06, NZ, LINE); nm = mat('mesh', '4A4450', .8, 0, 0)
for i in range(-52, 53): box(i*nx_/52-.005, i*nx_/52+.005, YN-.004, YN+.004, TZ, NZ-.05, nm)
for i in range(1, 8): box(-nx_, nx_, YN-.004, YN+.004, TZ+i*.056-.005, TZ+i*.056+.005, nm)
for x in (-nx_, nx_): box(x-.04, x+.04, YN-.05, YN+.05, TZ-.2, NZ+.02, BLACK)
# the surrounds, with the club's name
FNT = bpy.data.fonts.load(os.path.abspath('Montserrat-ExtraBold.ttf')); pn = mat('panel', '0E0B12', .6, 0, .1); tx_ = mat('name', 'FFFFFF', .6, .25)
for i in range(-3, 4): box(i*4.1-2, i*4.1+2, 6, 6.08, 0, 1.55, pn); word('TT SAINT JORY', .36, tx_, (i*4.1-.1, 5.98, 1.05), .005)
for i in range(-5, 4): box(-9.08, -9, i*4.1-2, i*4.1+2, 0, 1.55, pn)
box(-14.2, -14, -40, 40, -1, 40, mat('wall', '0A0A0A', .9, 0, 0))
# ---------- light: the table, the glow behind the last picture, and two lamps that travel with the camera for the close view
def lamp(loc, size, w_, h, par=None, aim=None):
    l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = w_; l.color = rgb(h)[:3]; l.specular_factor = .15; o = obj('l', l); o.location = loc; o.rotation_euler = (V(aim)-V(loc)).to_track_quat('-Z', 'Y').to_euler()
    if par: o.parent = par
    return o
lamp((0, -6, 9), 6, 620, 'FFF4F8', None, (0, -6, 0)); lamp((-7.5, -11.7, 4.5), 5, 2600, 'D41479', None, (-14, -11.7, 3.6)); k_ = .786
lamp((-.7*k_, .9*k_, .35*k_), 1.0*k_, 12.4, 'FFFFFF', CAM, (0, 0, -.98)); lamp((1.1*k_, -.5*k_, -.9*k_), .5*k_, .8, 'FF5AAE', CAM, (0, 0, -.98))
keep2 = set(bpy.data.objects)
# ---------- the story, in seconds
TOSS, HIT = .55, 1.27; B1, B2 = HIT+.08, HIT+.48; SET, END = 3.40, 5.90
G = 28.; CX, CY = 1.15, -.72; Z0 = 1.85; VT = 9.47; ZH = Z0+VT*(HIT-TOSS)-G/2*(HIT-TOSS)**2; RZ = TZ+RB
P1, P2, LAST = V((1.02, Y0-.80, RZ)), V((.12, Y1+.62, RZ)), V((0, Y1-1.55, 1.78))
def palm(t): z = K(t, (.30, 1.50), (.42, 1.44)) if t < .42 else 1.44+(Z0-1.44-.30)*clamp((t-.42)/(TOSS-.42))**2; return V((CX-.05, CY, z))
def flight(t):
    if t < TOSS: return palm(t)+V((.05, 0, .30))
    if t < HIT: q = t-TOSS; return V((CX, CY, Z0+VT*q-G/2*q*q))      # a straight toss
    if t < B1: u = (t-HIT)/(B1-HIT); return V((CX, CY, ZH)).lerp(P1, u)
    if t < B2: q = t-B1; d = B2-B1; c = P1.lerp(P2, q/d); return V((c.x, c.y, RZ+G/2*q*(d-q)))
    q = t-B2; tau = .125; return P2.lerp(LAST, 1-math.exp(-q/tau))+V((0, -.05*q, 0))
NT, PW = 5.5, 2.3; RATE = 2*pi*NT*PW/(SET-B2)
def spin(t): return -2*pi*NT*(1-clamp((t-B2)/(SET-B2)))**PW if t > B2 else -2*pi*NT-RATE*(B2-max(t, HIT))
EYE0 = V((0, -16, 4.6)); LAT = V((1, 0, 0))
def camera(t):
    """The receiver's eyes, a little closer on the server at first; then a slide round the ball, a quarter turn to its side."""
    g = K(t, (1.00, 0), (1.66, 1)); aim0 = V((.30, 0, 2.02)).lerp(V((.10, 0, .30)), g); lens = math.exp(K(t, (1.00, math.log(112)), (1.66, math.log(84)), (1.75, math.log(84)), (3.05, math.log(64))))
    pv = LAST+V((0, -.05*max(t-B2, 0), 0)); d0 = EYE0-LAST; r0 = d0.length; el0 = math.asin(d0.z/r0); e = ss((t-1.60)/1.42); az = pi/2*ss((t-1.68)/1.62); el = el0*(1-ss((t-1.60)/1.3)); dist = r0*(.92/r0)**e
    eye_ = pv+V((sin(az)*cos(el), -cos(az)*cos(el), sin(el)))*dist; eye_.z += .012*sin(1.5*t)*ss((t-3.3)/.8)
    return eye_, aim0.lerp(pv, ss((t-1.42)/.62)), lens
def open_hand(c):
    ball(.20, GLOVE, c, (1.05, 1, .42))
    for i, y in enumerate((-.15, -.05, .05, .15)): tube([c+V((.06, y, 0)), c+V((.34-.05*abs(i-1.4), y*1.35, .02))], .052, GLOVE); ball(.052, GLOVE, c+V((.34-.05*abs(i-1.4), y*1.35, .02)))
    tube([c+V((-.02, -.12, .02)), c+V((.08, -.29, .05))], .055, GLOVE)
def frame(t):
    for o in set(bpy.data.objects)-keep2: bpy.data.objects.remove(o)
    eye_, aim, CAM.data.lens = camera(t); CAM.location = eye_; rot = (aim-eye_).to_track_quat('-Z', 'Y'); CAM.rotation_euler = rot.to_euler(); ax = [rot @ V(q) for q in ((1, 0, 0), (0, 1, 0), (0, 0, -1))]
    B = flight(t); side = V((-1, 0, 0)).to_track_quat('-Z', 'Y')       # backspin: the top runs back to the server; the print is on the side, it turns like a wheel
    BALL.matrix_world = M.Translation(B) @ side.to_matrix().to_4x4() @ M.Rotation(-pi/2, 4, 'X') @ M.Rotation(spin(t), 4, 'Y')
    fade = ss((t-HIT)/.04)*(1-ss((t-B2-.10)/.30))
    if fade > .01:
        for off, long, wd in ((0, .13, .13), (.13, .09, .05), (-.13, .10, .05)):
            pts = [flight(max(HIT, t-.008-long*i/21))+ax[1]*off*(1-.7*i/21)+ax[2]*.08 for i in range(22)]
            if (pts[0]-pts[-1]).length > .05: tube(pts, wd*fade, mat('streak', 'E22289', .5, .6), lambda u: max(1-u, .02)**.8)
    for tb_, pb in ((B1, P1), (B2, P2)):       # a ring of light where it touches the table
        q = (t-tb_)/(.22 if tb_ == B1 else .13)
        if 0 <= q < 1: a_ = .18+.55*ss(q); tube([V((pb.x+a_*cos(2*pi*i/48), pb.y+a_*sin(2*pi*i/48), TZ+.02)) for i in range(49)], .022*(1-q)+.001, mat('ring', 'FFFFFF', .5, 1))
    # --- the server: still, the palm flat; he tosses, turns back, then cuts under the ball, down and forward
    back = K(t, (.50, 0), (1.02, 1), (1.12, 1), (HIT+.03, .15), (1.50, 0)); go = K(t, (1.10, 0), (HIT+.04, 1), (1.9, .5)); up_ = K(t, (.38, 0), (.50, -.05), (.72, .06), (1.10, .03), (HIT, -.10), (1.60, 0))
    sq = 1+up_; tilt = math.radians(5*back-6*go); yaw = .34+.20*back-.52*go; base = V((0, 0, LEG))
    X_ = M.Translation(V((.08*back-.05*go, .06*back-.20*go, .3*up_))) @ M.Translation(base) @ M.Rotation(tilt, 4, 'Y') @ M.Rotation(.10*go, 4, 'X') @ M.Rotation(yaw, 4, 'Z') @ M.Diagonal((1/math.sqrt(sq), 1, sq, 1)) @ M.Translation(-base); L = lambda x, y, d=0.: X_ @ P(x, y, d)
    for o in MARK: o.matrix_world = X_ @ M.Translation(P(0, 0)) @ M.Rotation(pi/2, 4, 'X')
    hold = set(bpy.data.objects); f = -.27; to = X_.inverted() @ B-P(1120, 520); look = (clamp(1.0*to.x/max(-to.y, .9), -.75, .75), clamp(1.0*to.z/max(-to.y, .9), -.65, .65))
    fierce = K(t, (.3, .35), (.9, .9), (1.4, .9), (1.8, .2)); lid = K(t, (0, .34), (.6, .30), (.85, .14), (1.2, .30), (1.6, .24)); tl = .14-.40*fierce; lo_ = 62*fierce
    eye(P(985, 505, -.10), .28, look, lid, -tl); eye(P(1262, 535, -.12), .28, look, lid, tl)
    brow(P(840, 330, -.33), P(960, 235, -.38), P(1090, 315+lo_, -.33), .055); brow(P(1180, 300+lo_, -.33), P(1310, 180+.3*lo_, -.38), P(1440, 275-.2*lo_, -.33), .055)
    sm = K(t, (0, .2), (.6, 0), (1.3, 0), (1.7, 1)); lips(P(1090, 860+30*(1-sm), f), P(1260, 905+80*sm, f-.02), P(1430, 870-35*sm, f))
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-hold: o.matrix_world = X_ @ o.matrix_world
    n_ = V((-.05, -.60, .80)).normalized(); u2 = V((-.95, -.12, -.18)).normalized(); hit = V((CX, CY, ZH))-n_*(RB+.05)-u2*.68      # the open blade slides under the back of the ball
    k0 = (V((2.05, -.45, 1.45)), V((-.15, -.35, .92)), V((-.25, -.95, .30))); k1 = (V((2.10, .05, 2.55)), V((-.30, .25, .92)), V((-.25, -.90, .42))); k2 = (hit, u2, n_); k3 = (V((1.52, -1.32, 1.36)), V((-.86, -.50, .02)), V((-.10, -.28, .95))); k4 = (V((1.55, -1.15, 1.52)), V((-.70, -.45, .40)), V((-.20, -.60, .75)))
    def mix(i):
        if t < 1.08: return K(t, (.50, k0[i]), (1.00, k1[i]))
        if t < HIT: a = (t-1.08)/(HIT-1.08); return k1[i].lerp(k2[i], a**1.7)
        return K(t, (HIT, k2[i]), (1.37, k3[i]), (1.60, k4[i]), (2.2, k0[i])) if t > 1.37 else k2[i].lerp(k3[i], 1-(1-(t-HIT)/.10)**2)
    hR, u_, fc = mix(0), mix(1), mix(2); pa = palm(min(t, TOSS)); hL = pa if t < TOSS else K(t, (TOSS, pa), (.66, pa+V((-.05, 0, .22))), (1.02, V((.05, -.95, 1.75))), (1.5, V((-.95, -.75, 1.45))))
    arm(L(1560, 1090), hR, V((.16, .05, -.26))); arm(L(560, 850), hL-V((.10, 0, .02)), V((-.15, -.30, -.22))); open_hand(hL); racket(hR, u_, -fc); hand(hR, u_.normalized())
    for e, a_, fx in ((-1, L(900, 1490), -.62), (1, L(1230, 1450), .68)): leg(a_, V((fx, -.15 if e < 0 else .12, .10)), V((e*.16, -.12, .02)), e)
    g_ = (t-HIT)/.16
    if 0 <= g_ < 1:
        for i in range(9): a = 2*pi*(i+.3)/9; d_ = ax[0]*cos(a)+ax[1]*sin(a); q0 = .30+.42*ss(g_); tube([V((CX, CY, ZH))+d_*q0, V((CX, CY, ZH))+d_*(q0+.28*sin(pi*min(g_+.2, 1)))], .022*(1-g_)+.002, mat('ray0', 'FFFFFF', .5, 1) if i % 2 else mat('ray1', 'E22289', .5, 1), lambda u: 1-.8*u)
    CAM.data.dof.use_dof = t > 1.9; CAM.data.dof.focus_distance = max((B-eye_).dot(ax[2])-RB*.8, .25); CAM.data.dof.aperture_fstop = 6.3
r.resolution_y = W*16//9//2*2; r.image_settings.color_mode = 'RGB'; CAM.data.clip_start = .05
def shot(path): r.filepath = path; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    for fr in FR:
        t = fr/30; n = 1 if t > SET+.10 else 9 if HIT-.1 < t < SET-.25 else 5     # moments of one exposure, half a picture long
        S.eevee.taa_render_samples = max(SPP//n, 4) if n > 1 else SPP
        if n == 1: frame(t); shot(f'{OUT}/f{fr:04d}.png'); continue
        acc = 0
        for i in range(n):
            frame(max(t+(i-n//2)/n*.5/30, 0)); q = f'{OUT}/_{fr}_{i}.png'; shot(q); im_ = bpy.data.images.load(q); a = np.empty(im_.size[0]*im_.size[1]*4, np.float32); im_.pixels.foreach_get(a); acc = acc+a**2.2/n; size = tuple(im_.size); bpy.data.images.remove(im_); os.remove(q)
        o_ = bpy.data.images.new('o', *size); o_.pixels.foreach_set((acc**(1/2.2)).astype(np.float32)); o_.filepath_raw = f'{OUT}/f{fr:04d}.png'; o_.file_format = 'PNG'; o_.save(); bpy.data.images.remove(o_)
