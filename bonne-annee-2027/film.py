"""Version 5, first person: a whole point. We serve, he pushes, we attack, he dives across and counters, our ball clips the net and hangs... and he unwinds the monster topspin: dead stop before our eyes, the wish, confetti.
blender -b --factory-startup -P film.py -- OUT WIDTH SAMPLES FROM-TO (or 10,50,90) ; 30 fps, 258 pictures. MOMENTS=n in the environment sets the moments of one fast exposure (16).
The tools, the hands, the hall come from base.py (version 4, unchanged). Every blow falls on the sixteenth notes of the music: BPM 140, son.py reads the same times."""
SRC = open('base.py').read()
exec(SRC.split("# ---------- the beat, in seconds")[0])
RED.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = rgb('D0141C')      # one red face, one black face, as the rules ask
SLOW = float(os.environ.get('SLOW', 1))      # SLOW=4: four pictures where the film has one
# ---------- the beat
S16 = 60/140/4; K16 = lambda k: 1.00+k*S16
TOSS, HIT1, B1, B2, M1, Q1, U2, Q2, M2, Q3, U3, NET, B3, HIT2 = .45, 1.00, 1.07, K16(4), K16(8), K16(12), K16(16), K16(18), K16(20), K16(22), K16(24), K16(26), K16(32), K16(36); HOLD = .10
R1, STOP = HIT2+3*S16-HOLD, HIT2+4*S16-HOLD; STOPF = STOP+HOLD; SET, END = HIT2+8*S16, 8.72
WARPS = ((M1, .03), (U2, .04), (M2, .055), (U3, .04), (NET, .05))
def story(t):
    """The picture holds a hair on each blow then catches up (the beat never slips); the monster topspin holds HOLD seconds for good."""
    for w0, d in WARPS:
        if w0 <= t < w0+3*d: return w0 if t < w0+d else w0+(t-w0-d)*1.5
    return t if t < HIT2 else max(HIT2, t-HOLD)
G = 28.; RZ = TZ+RB; HX, HY, ZR = .28, Y1-1.15, 1.72; VT = G*(HIT1-TOSS)/2; C2 = V((2.0, .30, 2.02)); PR = V((.10, Y1+1.55, RZ))
CM1, CU2, CM2, CU3 = V((1.45, .30, 1.85)), V((.60, Y1-.80, 2.40)), V((-1.95, -.10, 1.66)), V((-.52, Y1-.80, 2.35))
SEG = [(HIT1, V((HX, HY, ZR)), B1, V((.22, Y1+.95, RZ)), 0), (B1, None, B2, V((.95, Y0-1.45, RZ)), .66), (B2, None, M1, CM1, .45), (M1, None, Q1, V((.45, Y1+1.75, RZ)), .78), (Q1, None, U2, CU2, .42),
 (U2, None, Q2, V((-1.35, Y0-1.15, RZ)), .26), (Q2, None, M2, CM2, .16), (M2, None, Q3, V((-.35, Y1+1.6, RZ)), .42), (Q3, None, U3, CU3, .14), (U3, None, NET, V((.35, YN-.05, NZ+RB*.75)), .10), (NET, None, B3, V((1.15, Y0-1.45, RZ)), 1.55), (B3, None, HIT2, C2, .68)]
SEG = [(a, p if p is not None else SEG[i-1][3], b, q, h) for i, (a, p, b, q, h) in enumerate(SEG)]
EYE0, EYE1 = V((-.12, Y1-3.35, 3.90)), V((0, Y1-2.75, 3.35)); DIR1 = V((.03, 1, -.425)).normalized(); CLOSE = .92; LAST = EYE1+DIR1*CLOSE
exec("def E(t"+SRC.split("def E(t")[1].split("def flight(s):")[0])
def table(rows):
    """Poses in time order, (time, ease, {what: value}); what a pose does not name carries on to the next pose that names it. Gives get(what, s)."""
    ks = {}
    for t_, e_, d_ in rows:
        for a, v in d_.items(): ks.setdefault(a, []).append((t_, V(v) if isinstance(v, tuple) else v, e_))
    return lambda a, s: E(s, *ks[a])
def flight(s):
    if s < TOSS: return V((HX, HY, palm_z(s)+.27))
    if s < HIT1: q = s-TOSS; return V((HX, HY, ZR+VT*q-G/2*q*q))
    for a, p, b, q, h in SEG:
        if s < b: u = (s-a)/(b-a); c = p.lerp(q, u); c.z += 4*h*u*(1-u); return c
    if s < R1: return bez((C2, V((1.5, -2.6, 3.75)), V((.6, -6.6, 3.9)), PR), (s-HIT2)/(R1-HIT2))
    if s < STOP: u = (s-R1)/(STOP-R1); return PR.lerp(LAST, u)+V((0, 0, .35*sin(pi*u)*(1-u)))
    return LAST.copy()
def shake(t, t0, amp, f, d): q = t-t0; return V((0, 0, 0)) if q < 0 else V((.8*sin(f*q), 0, -sin(f*1.27*q)))*amp*math.exp(-d*q)
H = HIT2-1.72
CT = table([(0, 's', dict(e=(0, 0, 0), sl=-.50, xa=.10, lens=54.)), (TOSS, 's', dict(sl=-.47)), (HIT1-.06, 's', dict(e=(0, 0, 0))), (HIT1, 's', dict(sl=-.50, xa=.05, lens=56.)), (HIT1+.05, 'o', dict(e=(.03, .22, -.16))),
 (HIT1+.30, 'o', dict(e=(-.02, .05, -.2), sl=-.215, xa=.055, lens=80.)), (M1, 's', dict(e=(0, 0, -.15), sl=-.185, xa=.055, lens=98.)), (M1+.06, 'l', dict(lens=95.)), (Q1, 's', dict(e=(.18, 0, 0), sl=-.30, xa=.02, lens=58.)),
 (U2, 's', dict(e=(.36, -.05, .05), sl=-.345, xa=.01, lens=49.)), (U2+.07, 'o', dict(e=(.25, .22, -.12), sl=-.31)), (Q2+.02, 'o', dict(sl=-.205, xa=-.035, lens=74.)), (M2, 's', dict(e=(.05, .1, -.1), sl=-.195, xa=-.055, lens=92.)),
 (Q3, 'o', dict(sl=-.30, xa=-.02, lens=56.)), (U3, 's', dict(e=(-.24, -.05, .02), sl=-.345, xa=-.005, lens=49.)), (U3+.07, 'o', dict(e=(-.15, .22, -.14), sl=-.30)), (NET, 'o', dict(sl=-.215, xa=.02, lens=62.)),
 (NET+.32, 'o', dict(e=(-.05, .0, -.25), sl=-.150, xa=.055, lens=74.)), (B3, 's', dict(sl=-.192, xa=.055, lens=92.)), (HIT2, 's', dict(e=(-.05, .10, -.30), sl=-.150, xa=.050, lens=112.)), (HIT2+.06, 's', dict(sl=-.150, lens=104.)), (R1, 's', dict(sl=-.25, lens=72.)), (STOP, 'i', dict(sl=-.425, xa=.03, lens=64., e=tuple(EYE1-EYE0)))])
BLOWS = ((HIT1, .035, .05), (M1, .025, .04), (U2, .06, .09), (M2, .045, .08), (U3, .06, .09), (NET, .03, .03), (HIT2, .07, .09))
def camera(t):
    s = story(t); live = 1-ss((s-R1)/.1); hand_ = V((.030*sin(5.1*t)+.012*sin(11.3*t+1), 0, .022*sin(6.7*t+.4)+.008*sin(13.1*t)))*live; eye_ = EYE0+CT('e', s); lens = CT('lens', s); roll = .010*sin(3.1*t)*live
    for i, (b, a, z) in enumerate(BLOWS):
        if t >= b: k = clamp((t-b)/.03)*math.exp(-9*(t-b)); lens *= 1+z*k; eye_ = eye_+shake(t, b, a, 64, 14); roll += (.022 if i % 2 else -.022)*k
    fwd = V((CT('xa', s), 1, CT('sl', s))).normalized(); rec = 0 if t < STOPF else math.exp(-9*(t-STOPF))*cos(24*(t-STOPF)); eye_ = eye_+fwd*.13*rec+hand_+shake(t, STOPF, .055, 58, 10)
    if 'GROS' in os.environ: q = V((-.75-.35*ss((s-2.8)/.3), 1.2, 1.55)); eye_ = V((-.95, -7.2, 2.5)); return eye_, (q-eye_).normalized(), 62., 0.      # a closer, steady look at one gesture
    return eye_, fwd, lens, roll+.045*math.exp(-9*max(t-STOPF, 0))*sin(40*(t-STOPF))*(t > STOPF)
exec("def limb("+SRC.split("def limb(")[1].split("def glow_mat")[0])
# ---------- pop: a backdrop of rays and dots like the club's last cover, flat bursts on the blows, a white line round the mascot
def flat(name, h, k=1.): m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); e_ = n.nodes.new('ShaderNodeEmission'); o_ = n.nodes.new('ShaderNodeOutputMaterial'); e_.inputs[0].default_value = rgb(h); e_.inputs[1].default_value = k; n.links.new(e_.outputs[0], o_.inputs[0]); return m
def hull():
    """Only the far side shows: an inflated copy becomes a line round the shape."""
    m = bpy.data.materials.new('hull'); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); N = lambda q: n.nodes.new('ShaderNode'+q); g_, e_, tr_, mx, o_ = N('NewGeometry'), N('Emission'), N('BsdfTransparent'), N('MixShader'), N('OutputMaterial'); e_.inputs[0].default_value = (1, 1, 1, 1); L_ = n.links.new; L_(g_.outputs['Backfacing'], mx.inputs[0]); L_(tr_.outputs[0], mx.inputs[1]); L_(e_.outputs[0], mx.inputs[2]); L_(mx.outputs[0], o_.inputs[0]); m.surface_render_method = 'DITHERED'; return m
def poly(name, v, f, m): me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); COL.objects.link(o); o.visible_shadow = False; return o
WY = 9.6; SUN = V((0, WY, 3.6)); BACK, RAY, DISC, DOTS = flat('back', '3A0826'), flat('ray', '74104C'), flat('disc', '8E0B50'), flat('dots', 'FF4FA3', .8)
poly('back', [(-30, WY+.3, -6), (30, WY+.3, -6), (30, WY+.3, 30), (-30, WY+.3, 30)], [(0, 1, 2, 3)], BACK)
RAYS = poly('rays', sum([[(0, 0, 0), (34*cos(a), 0, 34*sin(a)), (34*cos(a+pi/18), 0, 34*sin(a+pi/18))] for a in [2*pi*i/18 for i in range(18)]], []), [(3*i, 3*i+1, 3*i+2) for i in range(18)], RAY); RAYS.location = SUN+V((0, .2, 0))
DISCO = poly('disc', [(cos(2*pi*i/120), 0, sin(2*pi*i/120)) for i in range(120)], [tuple(range(120))], DISC); DISCO.location = SUN+V((0, .1, 0))
dv, df = [], []
for i in range(-22, 23):
    for j in range(-22, 23):
        x, z = (i+.5*(j % 2))*.30, j*.26; d_ = math.hypot(x, z); q = .105*clamp((z+1.2*x+3.4)/7.5)
        if d_ < 5.4 and q > .012: k = len(dv); dv += [(x+q*cos(2*pi*a/14), 0, z+q*sin(2*pi*a/14)) for a in range(14)]; df.append(tuple(range(k, k+14)))
DOTO = poly('dots', dv, df, DOTS); DOTO.location = SUN+V((0, .05, 0))
OUTL = hull(); HULLS = []
for o in MARK:
    if o.dimensions.z < .3: continue      # the black line lies inside
    b_ = bmesh.new(); b_.from_mesh(bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))); bmesh.ops.remove_doubles(b_, verts=b_.verts, dist=.002); bmesh.ops.recalc_face_normals(b_, faces=b_.faces); b_.normal_update()
    for v in b_.verts: n_ = v.normal.copy(); n_.z = 0; v.co += (n_.normalized() if n_.length > .2 else n_)*.060
    me = bpy.data.meshes.new('hull'); b_.to_mesh(me); me.materials.clear(); me.materials.append(OUTL); [setattr(p, 'material_index', 0) for p in me.polygons]; c = bpy.data.objects.new('hull', me); COL.objects.link(c); c.visible_shadow = False; HULLS.append((c, o))
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.data.materials and o.data.materials[0] in (BW, BP): bpy.data.objects.remove(o)
SNOW, HOT, INK = flat('white', 'FFFFFF', 1.15), flat('hot', 'FF2E96', 1.1), flat('ink', '0A0A0A'); CONF = [SNOW, HOT, flat('pale', 'FFB3D6'), flat('deep', 'C10667')]
for m_ in (SNOW, HOT, INK, *CONF): m_.use_fake_user = True
FONTI = bpy.data.fonts.load(os.path.abspath('Montserrat-ExtraBoldItalic.ttf')); WORDS = {}
for s_ in ('PING', 'PONG'):
    cu = bpy.data.curves.new(s_, 'FONT'); cu.body = s_; cu.font = FONTI; cu.size = 4.6; cu.align_x = cu.align_y = 'CENTER'; cu.space_character = .92; o = bpy.data.objects.new(s_, cu); COL.objects.link(o); cu.materials.append(SNOW); o.visible_shadow = False; WORDS[s_] = o
keep2 = set(bpy.data.objects)
def burst(c, ax, q, big, seed):
    """A flat star that snaps open and is gone in five pictures, with dashes thrown out. q: 0 to 1."""
    rn = random.Random(seed); op = 1-(1-clamp(q/.35))**3; cl = ss((q-.35)/.65); at = lambda a, r_, d: c+(ax[0]*cos(a)+ax[1]*sin(a))*r_+ax[2]*d; n = 11; a0 = rn.uniform(0, 6)
    sp = [rn.uniform(.82, 1.2) for _ in range(n)]
    for m, k, d in ((HOT, 1., .34), (SNOW, .74, .32)):
        v = []; 
        for i in range(n):
            a = a0+2*pi*i/n; R_ = big*k*op*sp[i]; r_ = max(R_*.50, 0); hole = 1.02*cl
            v += [at(a, R_, d), at(a+pi/n, r_, d), at(a+pi/n, r_*hole if hole < 1 else r_, d), at(a, R_*hole if hole < 1 else R_, d)]
        if cl < .98: poly('b', v, [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(n)]+[(4*i+1, (4*i+4) % (4*n), (4*i+7) % (4*n), 4*i+2) for i in range(n)], m)
    for i in range(9):
        a = a0+2*pi*(i+.5)/9+rn.uniform(-.15, .15); r0 = big*(.95+.9*(1-(1-q)**2)); l = big*.42*(1-q); wd = big*.045*(1-q); nx = (-ax[0]*sin(a)+ax[1]*cos(a))*wd
        if l > .01: p = at(a, r0, .3); p2 = at(a, r0+l, .3); poly('d', [p-nx, p2, p+nx], [(0, 1, 2)], SNOW if i % 2 else HOT)
def confetti(t):
    """Two cannons on the sides when the ball stops dead, then it floats down round the wish, never in front of it."""
    q = t-STOPF-.03; rn = random.Random(7); vs = [[] for _ in CONF]
    if q <= 0: return
    f_ = V((CT('xa', STOP), 1, CT('sl', STOP))).normalized(); q_ = f_.to_track_quat('-Z', 'Y')
    for i in range(300):                  # placed in the picture: sx, sy from -1 to 1, each at its own depth behind the ball
        e = -1 if i % 2 else 1; dist = rn.uniform(1.9, 9.); f = 1-math.exp(-3.6*max(q-rn.uniform(0, .10), 0)); sx = e*(1.15-rn.uniform(.05, 2.0)*f)+.05*sin(3*q+i); sy = -.75+rn.uniform(.7, 2.5)*f-rn.uniform(.22, .50)*max(q-.18, 0); z_ = dist*rn.uniform(.0042, .0072)
        c = EYE1+q_ @ V((sx*.158*dist, sy*.281*dist, -dist)); R_ = M.Rotation(rn.uniform(0, 6)+q*rn.uniform(-9, 9), 3, V((rn.uniform(-1, 1), rn.uniform(-1, 1), rn.uniform(-1, 1))).normalized())
        vs[i % len(CONF)] += [c+R_ @ V((a*z_, 0, b_*z_*.6)) for a, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for m, v in zip(CONF, vs): poly('c', v, [tuple(range(4*i, 4*i+4)) for i in range(len(v)//4)], m)
# ---------- the mascot, pose by pose
def grip_at(c, n, u): return tuple(c-n.normalized()*(RB+.045)-u.normalized()*.68)
n1, u1 = V((-.05, -.95, .30)).normalized(), V((.80, -.10, .45)).normalized(); n2, u2 = V((.10, -.96, -.20)).normalized(), V((-.90, -.12, .36)).normalized(); n3, u3 = V((-.10, -.86, -.50)).normalized(), V((.86, -.10, .30)).normalized()
T3 = tuple
PT = table([(.95, 's', dict(yaw=.16, dz=.26, dx=0., dy=1.55, roll=0., lean=.07, sq=1., hR=(1.75, .75, 1.85), u=(.25, -.45, .85), f=(-.2, -.9, .3), hL=(-1.45, .70, 2.05), fl=(-.72, 1.25, 0), fr=(.84, 1.95, 0), fierce=.55, lid=.30, yell=0., smile=0., el=(.5, .4, -.8))),
 (1.12, 's', dict(dz=.36, sq=1.03)), (M1-.24, 'o', dict(yaw=.55, dz=.08, dx=.18, dy=1.65, lean=.12, sq=.93, roll=.08, hR=(1.60, 1.55, 2.0), u=(.55, .15, .80), f=(-.1, -.9, .35), hL=(-1.0, .2, 2.0), fl=(-.88, 1.25, 0), fr=(1.10, 1.75, 0))),
 (M1, 'i', dict(yaw=-.05, dz=.34, dx=.10, dy=1.35, lean=.14, sq=1.06, roll=-.03, hR=grip_at(CM1, n1, u1), u=T3(u1), f=T3(n1), hL=(-1.5, .9, 1.9))), (M1+.11, 'o', dict(yaw=-.22, hR=(.95, -.55, 2.15), u=(.70, -.35, .60), f=(-.1, -.8, .55), smile=1.)),
 (Q1, 's', dict(yaw=.10, dz=.22, dx=0., dy=1.55, lean=.07, sq=1., roll=0., hR=(1.55, .6, 1.9), u=(.25, -.45, .85), f=(-.2, -.9, .2), hL=(-1.4, .6, 2.0), fl=(-.85, 1.25, 0), fr=(.95, 1.80, 0), fierce=.45, lid=.34)), (U2-.10, 's', dict(dz=.16, sq=.97, smile=1.)),
 (U2+.07, 'o', dict(dz=.62, sq=1.13, fierce=0., lid=.0, smile=0., hL=(-1.75, .5, 2.6), hR=(1.45, .6, 2.3), u=(.20, -.45, .87), f=(-.35, -.85, .2), fl=(-.95, 1.25, 0), fr=(.85, 1.7, 0))),
 (U2+.20, 's', dict(hR=(-.05, .25, 1.75), u=(-.20, -.70, .68), f=(-.93, .10, -.10), el=(.8, -.2, -.6))),
 (M2-.13, 'o', dict(yaw=-.34, dz=-.04, dx=-1.12, dy=1.42, roll=-.06, lean=.16, sq=.90, hR=(-.98, .36, 1.30), u=(-.93, .22, -.18), f=(.22, .84, .48), el=(.9, -.5, -.25), hL=(-2.35, .75, 1.75), fl=(-2.05, 1.20, 0), fr=(-.25, 1.45, 0), fierce=.9, lid=.2)),
 (M2, 'i', dict(yaw=-.04, dz=.26, dx=-1.15, dy=1.32, roll=-.04, sq=1.05, lean=.13, hR=grip_at(CM2, n2, u2), u=T3(u2), f=T3(-n2), hL=(-2.6, 1.0, 1.9), yell=.8)),
 (M2+.10, 'o', dict(yaw=.16, dz=.34, roll=-.02, hR=(-1.42, -.80, 1.84), u=(-.80, -.48, .36), f=(-.50, .82, .22), hL=(-2.65, 1.15, 1.85), yell=.7)),
 (M2+.24, 's', dict(hR=(-.85, -.30, 1.75), u=(-.20, -.70, .68), f=(-.93, -.10, -.10), el=(.7, -.1, -.7))),
 (U3-.08, 's', dict(yaw=.12, dz=.20, dx=-.62, dy=1.5, roll=0., sq=.97, lean=.07, hR=(.85, .6, 1.9), u=(.25, -.45, .85), f=(-.2, -.9, .2), el=(.5, .4, -.8), hL=(-2.0, .6, 2.0), fl=(-1.65, 1.25, 0), fr=(.25, 1.8, 0), fierce=.6, lid=.2, yell=0.)), (NET, 's', dict(dz=.12, sq=.94, dx=-.55)),
 (NET+.10, 'o', dict(dz=.66, sq=1.15, dx=-.45, fierce=0., lid=0., hL=(-1.95, .4, 2.75), hR=(1.0, .5, 2.55), smile=-.6)), (NET+.34, 's', dict(dz=.18, sq=.97, dx=-.10, fierce=.3, lid=.08, fl=(-.95, 1.25, 0), fr=(.95, 1.9, 0), smile=0., yaw=.16, dy=1.55, lean=.05)),
 (1.05+H-.02, 's', dict(dz=.34, dx=.15, hR=(1.8, .8, 1.9), u=(.3, -.35, .85), f=(-.2, -.9, .3), hL=(-1.45, .7, 2.05), smile=1., fierce=.9, lid=.34)), (1.20+H, 's', dict(hR=(2.05, 1.5, 1.9), u=(.7, .1, .6), roll=0., fl=(-.88, 1.25, 0), fr=(1.12, 1.95, 0))),
 (1.44+H, 'o', dict(yaw=.98, dz=-.12, dx=.42, dy=1.80, roll=.20, lean=.16, sq=.90, hR=(2.22, 2.85, .98), u=(.84, .35, -.42), f=(-.15, -.80, -.55), hL=(-.25, .30, 1.72), fierce=1.)), (1.585+H, 's', dict(yaw=1.08, dz=-.19, dx=.46, dy=1.84, roll=.23, sq=.87, hR=(2.16, 3.02, .78), u=(.76, .45, -.55), hL=(-.15, .25, 1.78), lid=.40)),
 (HIT2-.05, 's', dict(yell=0., smile=1.)), (HIT2, 'i', dict(yaw=.05, dz=.46, dx=.12, dy=1.28, roll=-.06, lean=.05, sq=1.13, hR=grip_at(C2, n3, u3), u=T3(u3), f=T3(n3), hL=(-1.35, .55, 2.0), fierce=1., lid=.08, yell=1.)), (HIT2+.055, 'l', dict(hR=(1.30, -.30, 2.85), u=(.25, -.42, .87), f=(-.55, -.55, -.60))),
 (HIT2+.12, 'o', dict(yaw=-.62, dz=.78, dx=-.28, dy=.95, roll=-.24, lean=.20, sq=1.06, hR=(.45, .05, 3.62), u=(-.72, .10, .62), f=(-.45, -.75, -.48), hL=(-1.95, 1.35, 1.95), fl=(-.88, 1.15, .08), fr=(.57, 1.2, .2))), (HIT2+.28, 's', dict(dz=.16, sq=.93, hR=(.30, .15, 3.60), u=(-.78, .15, .50), yell=.9, lid=.12, fl=(-.88, 1.15, 0), fr=(.57, 1.2, 0))),
 (HIT2+.62, 's', dict(yaw=-.10, dz=.30, dx=-.15, dy=1.15, roll=-.04, lean=.06, sq=1., hR=(1.45, .35, 2.55), u=(.20, -.35, .9), f=(-.2, -.9, .3), hL=(-1.75, .45, 2.6), fierce=.1, lid=.10, yell=.9))])
def player(s, t, B):
    """The mascot, from the table of poses; he hops with both arms up when the wish has landed."""
    p_ = lambda a: PT(a, s); idle = 1-ss((s-.95)/.2); joy = ss((t-SET)/.2); hop = abs(sin(2*pi*1.55*s))*.07*idle+abs(sin(pi*(t-SET)/(4*S16)))*.42*joy
    yaw, dz, dx, dy, roll, lean, sq = (p_(a) for a in ('yaw', 'dz', 'dx', 'dy', 'roll', 'lean', 'sq')); dz += hop; sq -= .35*hop*idle; roll += .09*joy*sin(pi*(t-SET)/(4*S16))
    base = V((0, 0, LEG)); X_ = M.Translation(V((dx, dy, dz))) @ M.Translation(base) @ M.Rotation(roll, 4, 'Y') @ M.Rotation(lean, 4, 'X') @ M.Rotation(yaw, 4, 'Z') @ M.Diagonal((1/math.sqrt(sq), 1, sq, 1)) @ M.Translation(-base); L = lambda x, y, d=0.: X_ @ P(x, y, d)
    for o in MARK: o.matrix_world = X_ @ M.Translation(P(0, 0)) @ M.Rotation(pi/2, 4, 'X')
    for c, o in HULLS: c.matrix_world = o.matrix_world
    hold = set(bpy.data.objects); f = -.27; to = X_.inverted() @ B-P(1120, 520); q = max(-to.y, .9); look = (clamp(to.x/q, -.75, .75), clamp(to.z/q-.05, -.65, .65)); fierce, lid, yell, smile = (p_(a) for a in ('fierce', 'lid', 'yell', 'smile')); tl = .14-.42*fierce; lo_ = 66*fierce; up = 60*(1-clamp(fierce/.3))
    eye(P(985, 505, -.10), .28, look, lid, -tl); eye(P(1262, 535, -.12), .28, look, lid, tl)
    brow(P(840, 330-20*fierce-up, -.33), P(960, 235+30*fierce-up, -.38), P(1090, 315+lo_-up, -.33), .058); brow(P(1180, 300+lo_-up, -.33), P(1310, 200+.4*lo_-up, -.38), P(1440, 275-.3*lo_-up, -.33), .058)
    if yell > .15: grin(P(1262, 800, f), .31, .36*yell)
    elif smile < -.2: tube([P(1262+52*cos(a), 865+62*sin(a), f-.02) for a in [2*pi*i/24 for i in range(25)]], .035, BLACK)
    else: lips(P(1090, 885-20*smile, f), P(1260, 872+110*smile, f-.02), P(1430, 850-10*smile, f))
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-hold: o.matrix_world = X_ @ o.matrix_world
    hR, u_, fc, hL = (p_(a) for a in ('hR', 'u', 'f', 'hL')); lift = V((0, 0, hop*.9+.35*joy)); hR = hR+lift; hL = hL+lift
    dR = limb(L(1560, 1090), hR, 1.75, p_('el'), .115, .085, FLAT); cuff(hR, dR); inst(GRIP, racket(hR, u_, -fc))
    dL = limb(L(560, 850), hL, 1.75, V((-.5, .2, -.8)), .115, .085, FLAT); cuff(hL, dL); inst(FIST if 1.5+H < s < HIT2+.3 or M2-.3 < s < M2+.2 else OPEN, M.Translation(hL) @ frame_of(dL, V((0, -.5, .8))).to_4x4())
    for e, a_, k in ((-1, L(900, 1480), 'fl'), (1, L(1230, 1440), 'fr')):
        g = p_(k); v_ = abs(PT(k, s+.03).x-PT(k, s-.03).x)/.06; ft = V((g.x, g.y, .10+g.z+min(v_*.07, .30)+max(dz-hop-.50, 0)*.7+hop*.95)); limb(a_, ft+V((0, 0, .12)), 1.12, V((e*.55, -.9, .15)), .125, .10, FLAT)
        tube([ft+V((0, 0, .13)), ft+V((0, 0, .30))], .145, GL); ball(.21, BLACK, ft+V((e*.06, -.10, .03)), (1.05, 1.5, .64)); ball(.215, GL, ft+V((e*.06, -.10, -.045)), (1.1, 1.55, .36)); tube([ft+V((e*.06-.14, -.24, .12)), ft+V((e*.06+.14, -.24, .12))], .024, FLAT)
# ---------- our own hands
def rk(c, n, u): return tuple(c-n.normalized()*(RB+.05)-u.normalized()*.68)
m1, w1 = V((-.25, .62, .74)).normalized(), V((-.93, .10, -.05)).normalized(); m2, w2 = V((-.12, .95, -.28)).normalized(), V((.38, .10, .92)).normalized(); m3, w3 = V((.14, .95, -.25)).normalized(), V((-.55, .10, .83)).normalized()
UT = table([(.30, 's', dict(h=(1.22, HY+.05, 1.55), u=(-.45, .25, .85), n=(0.2, -0.9, 0.2))), (.84, 's', dict(h=(1.50, HY-.35, 2.28), u=(-.35, -.05, .93), n=(0.35, -0.8, -0.3))), (HIT1, 'i', dict(h=rk(V((HX, HY, ZR)), m1, w1), u=T3(w1), n=T3(-m1))), (HIT1+.10, 'o', dict(h=(.20, HY+.55, 1.20), u=(-.80, .55, .15), n=(0.1, -0.3, -0.95))),
 (HIT1+.45, 's', dict(h=(.80, HY+.3, 1.25), u=(-.3, .3, .88), n=(0.1, -0.9, -0.2))), (Q1-.02, 's', dict(h=(.95, HY+.2, 1.45), u=(-.15, .2, .95), n=(0.1, -0.95, -0))), (U2-.16, 'o', dict(h=(1.30, HY-.25, 1.35), u=(.75, -.15, .55), n=(0.3, -0.9, 0.2))), (U2, 'i', dict(h=rk(CU2, m2, w2), u=T3(w2), n=T3(-m2))), (U2+.10, 'o', dict(h=(-.15, HY+.75, 2.55), u=(-.55, .30, .75), n=(0.45, -0.6, 0.6))),
 (M2-.02, 's', dict(h=(.45, HY+.3, 1.35), u=(-.25, .45, .85), n=(.95, .15, 0))), (U3-.13, 'o', dict(h=(-.10, HY-.15, 1.30), u=(-.85, -.05, .45), n=(.25, .9, -.2))), (U3, 'i', dict(h=rk(CU3, m3, w3), u=T3(w3), n=T3(m3))), (U3+.10, 'o', dict(h=(.62, HY+.75, 2.45), u=(.45, .30, .80), n=(.35, .7, -.6))), (NET+.25, 's', dict(h=(.85, HY+.2, 1.1), u=(-.2, .3, .9), n=(-.1, .95, 0))), (B3, 's', dict(h=(1.0, HY, .3)))])
def us(s):
    if s < 1.02:
        c = V((HX-.03, HY, palm_z(s)+.02))+V((-.9, -.5, 0))*ss((s-TOSS-.10)/.35); d = V((.80, .42, .22)).normalized(); inst(OPEN, M.Translation(c) @ frame_of(V((1, .35, 0)), V((0, 0, 1))).to_4x4() @ M.Scale(1.05, 4)); cuff(c-V((.03, .01, .02)), d, FLAT, .125); tube([c-d*(.18+.25*i) for i in range(7)], 1, mat('sleeve', '15111A', .7, 0, .05), lambda k: .105+.06*k)
    if s < B3: h = UT('h', s); inst(GRIP, racket(h, UT('u', s), UT('n', s))); d = (h-V((1.35, HY-2.0, 1.0))).normalized(); cuff(h, d, FLAT, .125); tube([h-d*(.20+.25*i) for i in range(7)], 1, mat('sleeve', '15111A', .7, 0, .05), lambda k: .105+.06*k)
HITS = ((HIT1, V((HX, HY, ZR)), .62, 'PING'), (M1, CM1, 1.25, 'PONG'), (U2, CU2, .80, 'PING'), (M2, CM2, 1.2, 'PONG'), (U3, CU3, .80, 'PING'), (HIT2, C2, 2.6, 'PONG'))
def frame(t):
    for o in set(bpy.data.objects)-keep2: bpy.data.objects.remove(o)
    s = story(t); eye_, fwd, CAM.data.lens, roll = camera(t); rot = fwd.to_track_quat('-Z', 'Y').to_matrix() @ M.Rotation(roll, 3, 'Z'); C = M.Translation(eye_) @ rot.to_4x4(); CAM.matrix_world = C; ax = [rot @ V(q) for q in ((1, 0, 0), (0, 1, 0), (0, 0, -1))]
    B = flight(s); u = clamp((t-STOPF)/(SET-STOPF)); last = max([b for b, *_ in HITS if b <= s], default=0)
    th = -2*pi*1.25*(1-u)**2.4-.05*math.exp(-6*max(t-SET+.12, 0))*sin(22*(t-SET+.12))*(t > SET-.12) if t > STOPF else -2*pi*1.25-2*pi*11*(STOP-s) if s > HIT2 else .5+2*pi*(7 if last in (HIT1, M1) else -8)*(s-last)*(s > HIT1)
    BALL.matrix_world = M.Translation(B) @ rot.to_4x4() @ M.Rotation(-pi/2, 4, 'X') @ M.Rotation(th, 4, 'X')
    if HIT2 <= t <= HIT2+HOLD: BALL.matrix_world = M.Translation(B) @ n3.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ M.Diagonal((1.11, 1.11, .78, 1)) @ M.Rotation(.5, 4, 'X')
    player(s, t, B); us(s)
    if s > HIT1+.01 and t < STOPF+.12:
        big = s > HIT2; fade = 1-ss((t-STOPF)/.12); pts = [flight(max(last, s-.004-(.13 if big else .11)*i/29))+ax[2]*.08 for i in range(30)]
        if s-last > .035 and not NET < s < HIT2 and (pts[0]-pts[-1]).length > .05: tube(pts, (.19 if big else .13)*fade+.001, mat('streak', 'E22289', .5, 1.3), lambda u: max(1-u, .02)**.9)
    for tb_, big in ((B1, .5), (B2, .5), (Q1, .6), (Q2, .6), (Q3, .7), (B3, .5), (R1, 1.3)):
        q = (s-tb_)/(.15+.05*big); pb = flight(tb_)
        if 0 <= q < 1: a_ = .16+.65*big*(1-(1-q)**2); tube([V((pb.x+a_*cos(2*pi*i/60), pb.y+a_*sin(2*pi*i/60), TZ+.02)) for i in range(61)], .030*(1-q)+.001, mat('ring', 'FFFFFF', .5, 2))
    fl = 0
    for i, (b, c, big, wd) in enumerate(HITS):
        d_ = .14 if b < HIT2 else .30; q = (t-b)/d_; o = WORDS[wd]
        if 0 <= q < 1: burst(c, ax, q, big, 11+i)
        if t >= b: fl = math.exp(-(13 if b < HIT2 else 7)*(t-b))
    k = [(t-b, wd, i) for i, (b, *_, wd) in enumerate(HITS[:-1]) if 0 <= t-b < .34]
    for o in WORDS.values(): o.hide_render = True
    if k: q, wd, i = k[-1]; o = WORDS[wd]; o.hide_render = False; z_ = (1.18-.18*ss((q-.05)/.07) if q > .05 else .4+.78*q/.05)*(1-ss((q-.26)/.08))*min(1, 62/CAM.data.lens)+.001; o.matrix_world = M.Translation(V((eye_.x+fwd.x/fwd.y*(WY-.3-eye_.y), WY-.3, 4.5))) @ M.Rotation((-.10, .10)[i % 2], 4, 'Y') @ M.Rotation(pi/2, 4, 'X') @ M.Scale(z_, 4)
    fe = math.exp(-5*(t-STOPF)) if t >= STOPF else 0; fl = max(fl, fe)
    col = lambda m, h0, h1, k: m.node_tree.nodes['Emission'].inputs[0].__setattr__('default_value', tuple(a+(b-a)*clamp(k) for a, b in zip(rgb(h0), rgb(h1))))
    col(BACK, '3A0826', '8A0F57', fl); col(RAY, '74104C', 'FF2E96', fl); col(DISC, '8E0B50', 'FF5FB0', fl); RAYS.rotation_euler = (0, .10*t+.25*sum(1-math.exp(-10*max(t-b, 0)) for b, *_ in HITS), 0); z_ = 5.4*(1+.10*fl); DISCO.scale = (z_, 1, z_); DOTO.scale = (1+.10*fl, 1, 1+.10*fl); WALLG.energy = 600
    S.view_settings.exposure = .1+.16*fl*(t < STOPF)+.10*fe
    if HIT2+HOLD < t < STOPF-.045:             # the edges of the picture rush towards us
        rn = random.Random(int(t*30)); asp = 16/9; zc = .6; hw = zc*18/CAM.data.lens
        for i in range(26): a = 2*pi*(i+rn.random())/26; r0, r1 = hw*rn.uniform(1.02, 1.5), hw*2.4; w_ = .034*hw*rn.uniform(.5, 1.6); d = ax[0]*cos(a)*.60+ax[1]*sin(a); n_ = -ax[0]*sin(a)+ax[1]*cos(a)*.6; c = eye_+ax[2]*zc; poly('v', [c+d*r0, c+d*r1-n_*w_, c+d*r1+n_*w_], [(0, 1, 2)], SNOW if i % 3 else HOT)
    if 0 <= t-NET < .14: burst(flight(NET), ax, (t-NET)/.14, .55, 29)
    confetti(t)
    d = CAM.data.dof; d.use_dof = True; d.focus_distance = 14.5 if s < HIT2 else E(s, (HIT2, 14.5), (STOP, .74, 's')) if s < STOP-.001 else max(-(C.inverted() @ B).z-RB*.8, .25); d.aperture_fstop = E(s, (HIT1, 9.), (B3, 9.), (HIT2, 5.), (R1, 4.), (STOP, 6.5))
    if HIT2+HOLD < t < STOPF-.02: d.aperture_fstop = 40.
TAIL = SRC.split("r.resolution_y = W*16")[1]; exec("r.resolution_y = W*16"+TAIL.replace("return NM*4//3 if HIT2-.16 < t < STOPF+.05 else NM if TOSS-.10 < t < SET+.02 else max(NM//3, 1)", "return NM*4//3 if HIT2-.16 < t < STOPF+.05 else NM if TOSS-.10 < t < SET+.25 else max(NM//2, 1)").replace("t > SET+.15", "False").replace("t = fr/30+.12", "t = fr/30/SLOW+.12").replace("*.55/30", "*.55/30/SLOW"))
