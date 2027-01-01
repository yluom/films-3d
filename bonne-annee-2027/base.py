"""Version 4, first person: we serve, the mascot answers with a monster topspin, the ball is back in a third of a second and stops dead before our eyes: the wish.
blender -b --factory-startup -P film.py -- OUT WIDTH SAMPLES FROM-TO (or 10,50,90) ; 30 fps, 150 pictures. MOMENTS=n in the environment sets the moments of one fast exposure (16)."""
exec(open('film-v3.py').read().split("# ---------- the story, in seconds")[0])
import os, random
# ---------- hands modelled once: balls and capsules melted together, then smoothed
def melt(name, blobs, m, vox=.016):
    b = bmesh.new()
    for c, r_ in blobs: bmesh.ops.create_icosphere(b, subdivisions=3, radius=r_, matrix=M.Translation(c))
    me = bpy.data.meshes.new(name); b.to_mesh(me); o = obj(name, me, m); k = o.modifiers.new('r', 'REMESH'); k.mode = 'VOXEL'; k.voxel_size = vox; k = o.modifiers.new('s', 'SMOOTH'); k.factor = .6; k.iterations = 9
    d = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); d.use_fake_user = True
    for p in d.polygons: p.use_smooth = True
    return d
def caps(a, b_, r0, r1, n=9): a, b_ = V(a), V(b_); return [(a.lerp(b_, i/(n-1)), r0+(r1-r0)*i/(n-1)) for i in range(n)]
def bent(pts, r0, r1): out = []; n = len(pts)-1; [out.extend(caps(pts[i], pts[i+1], r0+(r1-r0)*i/n, r0+(r1-r0)*(i+1)/n, 6)) for i in range(n)]; return out
GL = mat('glove2', 'F7F4F8', .55, 0, .08)
OPEN = melt('open', [(V((x, y, -.01*abs(y)*20*.2)), .085) for x in (-.10, -.02, .06) for y in (-.11, -.03, .05, .12)]+sum([bent([(.08, y, 0), (.20+l*.3, y*1.18, .0), (.30+l, y*1.30, .035)], .062, .050) for y, l in ((-.125, .0), (-.04, .05), (.045, .04), (.125, -.02))], [])+bent([(-.06, -.12, .0), (.01, -.23, .03), (.10, -.29, .07)], .066, .050)+caps((-.22, 0, -.01), (-.10, 0, -.01), .085, .09), GL)
def arcf(y, a0, a1, R, r_, n=12): return [(V((R*cos(a0+(a1-a0)*i/n), y, R*sin(a0+(a1-a0)*i/n))), r_) for i in range(n+1)]
GRIP = melt('grip', sum([arcf(y, math.radians(35), math.radians(300), .118, .060) for y in (-.17, -.075, .02, .11)], [])+caps((.12, -.15, 0), (.12, .08, 0), .085, .085)+bent([(.12, .06, .02), (.07, .18, .09), (-.01, .26, .085)], .062, .050)+caps((.13, -.05, 0), (.24, -.10, 0), .09, .085), GL)
FIST = melt('fist', [(V((0, 0, 0)), .135)]+sum([bent([(-.02, y, .10), (.115, y, .085), (.125, y, -.02), (.03, y, -.06)], .056, .052) for y in (-.12, -.04, .04, .12)], [])+bent([(.02, -.16, .03), (.12, -.15, -.02), (.15, -.06, -.05)], .056, .048)+caps((-.20, 0, 0), (-.05, 0, 0), .085, .11), GL)
def inst(d, mx): o = bpy.data.objects.new('h', d); COL.objects.link(o); o.matrix_world = mx; return o
def frame_of(x, z): x = x.normalized(); y = z.cross(x).normalized(); z = x.cross(y); return M((x, y, z)).transposed()
# ---------- the hall, richer: light bars and small lights behind, more contrast
for o in list(bpy.data.objects):
    if o.type == 'LIGHT' and o.parent is None: bpy.data.objects.remove(o)
LAMP = mat('lamp', 'FFF2F8', .5, 14.); LAMPP = mat('lampp', 'FF4FA6', .5, 9.); TRUSS = mat('truss', '1A171F', .4, 0, .2); BEAMS = []
def beam_mat(name, h, k):
    """A shaft of light in the haze: bright at the lamp, soft at its edges, gone before the floor."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); N = lambda q: n.nodes.new('ShaderNode'+q); out, mx, tr_, em, lw, tc_, sp, p1, p2, mu, mg = N('OutputMaterial'), N('AddShader'), N('BsdfTransparent'), N('Emission'), N('LayerWeight'), N('TexCoord'), N('SeparateXYZ'), N('Math'), N('Math'), N('Math'), N('Math')
    lw.inputs[0].default_value = .5; em.inputs[0].default_value = rgb(h); L_ = n.links.new; iv = N('Math'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; L_(lw.outputs['Facing'], iv.inputs[1]); p1.operation = 'POWER'; p1.inputs[1].default_value = 2.2; L_(iv.outputs[0], p1.inputs[0]); L_(tc_.outputs['Generated'], sp.inputs[0]); p2.operation = 'POWER'; p2.inputs[1].default_value = 2.0; L_(sp.outputs[2], p2.inputs[0]); mu.operation = 'MULTIPLY'; L_(p1.outputs[0], mu.inputs[0]); L_(p2.outputs[0], mu.inputs[1]); mg.operation = 'MULTIPLY'; mg.inputs[1].default_value = k; L_(mu.outputs[0], mg.inputs[0]); L_(mg.outputs[0], em.inputs[1]); L_(tr_.outputs[0], mx.inputs[0]); L_(em.outputs[0], mx.inputs[1]); L_(mx.outputs[0], out.inputs[0]); m.surface_render_method = 'BLENDED'; BEAMS.append((mg.inputs[1], k)); return m
BW, BP = beam_mat('beamw', 'FFE6F2', .42), beam_mat('beamp', 'F02C92', .85); ZT = 8.3
for z in (ZT+.25, ZT+.75): box(-14, 14, 10.95, 11.05, z-.035, z+.035, TRUSS)
for i in range(-20, 21): tube([V((i*.7, 11, ZT+.25)), V((i*.7+.35, 11, ZT+.75)), V((i*.7+.7, 11, ZT+.25))], .022, TRUSS)
for i in range(-5, 6):
    x = i*1.9; d = V((-.52*i/5*(1 if i % 2 else -.6)+.10*(i == 0), -.10, -1)).normalized(); c = V((x, 11, ZT)); pink = i % 2 != 0; long = 8.6
    bpy.ops.mesh.primitive_cone_add(vertices=72, radius1=1.15, radius2=.11, depth=long, end_fill_type='NOTHING'); o = bpy.context.object; o.matrix_world = M.Translation(c+d*long/2) @ (-d).to_track_quat('Z', 'Y').to_matrix().to_4x4(); o.data.materials.append(BP if pink else BW); o.visible_shadow = False
    for p in o.data.polygons: p.use_smooth = True
    ball(.13, LAMPP if pink else LAMP, c, (1, 1, .7)); bpy.ops.mesh.primitive_cylinder_add(radius=.19, depth=.36, vertices=40); o = bpy.context.object; o.data.materials.append(TRUSS); o.matrix_world = M.Translation(c-d*.17) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
area((-3.5, -3, 9), (0, 0, 1.4), 2.2, 1150, 'FFF6F0'); area((-6.5, 6.5, 6), (0, 1.5, 2.2), 1.6, 1500, 'FFFFFF'); area((6.5, 6, 5), (0, 1.5, 2), 1.6, 1700, 'FF4FA6'); area((4.5, -7, 3.2), (0, 1, 2), 3.5, 130, 'FFC4E0')
area((0, -7.5, 9), (0, -7.5, 0), 3.5, 700, 'FFF4F8'); area((0, 9, 1.0), (0, 14, 4), 4, 2600, 'D41479')
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.parent is None and o.location.y > 5: o.data.specular_factor = .03
    if o.type == 'LIGHT' and abs(o.location.y-9) < .01: WALLG = o.data
w.node_tree.nodes['Background'].inputs[1].default_value = .10
next(n for n in tb.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Roughness'].default_value = .24
keep2 = set(bpy.data.objects)
# ---------- the beat, in seconds of the story; the picture freezes HOLD seconds on the blow
TOSS, HIT1, B1, B2, HIT2, R1, STOP = .45, 1.00, 1.07, 1.45, 1.72, 1.95, 2.06; HOLD = .10; STOPF = STOP+HOLD; SET, END = STOPF+.52, 5.0
def story(t): return t if t < HIT2 else max(HIT2, t-HOLD)
G = 28.; RZ = TZ+RB; HX, HY, ZR = .28, Y1-1.15, 1.72; VT = G*(HIT1-TOSS)/2
PA, PB, C2, PR = V((.22, Y1+.95, RZ)), V((1.15, Y0-1.45, RZ)), V((2.0, .30, 2.02)), V((.10, Y1+1.55, RZ))
EYE0, EYE1 = V((-.12, Y1-3.35, 3.90)), V((0, Y1-2.75, 3.35)); DIR1 = V((.03, 1, -.425)).normalized(); CLOSE = .92; LAST = EYE1+DIR1*CLOSE
def E(t, *k):
    """Keys (time, value, ease): 'i' starts slowly and slams, 'o' bursts and settles, 's' both, 'l' straight."""
    if t <= k[0][0]: return k[0][1]
    for a, b in zip(k, k[1:]):
        if t < b[0]:
            u = (t-a[0])/(b[0]-a[0]); e = b[2] if len(b) > 2 else 's'; u = {'i': u**2.6, 'o': 1-(1-u)**3, 's': u*u*(3-2*u), 'l': u}[e]; return a[1]+(b[1]-a[1])*u
    return k[-1][1]
def bez(p, u): v = 1-u; return p[0]*v**3+p[1]*3*u*v*v+p[2]*3*u*u*v+p[3]*u**3
def palm_z(s): return E(s, (.10, 1.50), (.30, 1.36), (TOSS, ZR-.27, 'i'), (TOSS+.12, ZR-.05, 'o'), (.95, .9))
def flight(s):
    if s < TOSS: return V((HX, HY, palm_z(s)+.27))
    if s < HIT1: q = s-TOSS; return V((HX, HY, ZR+VT*q-G/2*q*q))
    if s < B1: return V((HX, HY, ZR)).lerp(PA, (s-HIT1)/(B1-HIT1))
    if s < B2: q = s-B1; d = B2-B1; c = PA.lerp(PB, q/d); return V((c.x, c.y, RZ+.66*4*(q/d)*(1-q/d)))
    if s < HIT2: q = s-B2; d = HIT2-B2; c = PB.lerp(C2, q/d); return V((c.x, c.y, RZ+((C2.z-RZ+G/2*d*d)/d)*q-G/2*q*q))
    if s < R1: return bez((C2, V((1.5, -2.6, 3.75)), V((.6, -6.6, 3.9)), PR), (s-HIT2)/(R1-HIT2))
    if s < STOP: u = (s-R1)/(STOP-R1); return PR.lerp(LAST, u)+V((0, 0, .35*sin(pi*u)*(1-u)))
    return LAST.copy()
def shake(t, t0, amp, f, d): q = t-t0; return V((0, 0, 0)) if q < 0 else V((.8*sin(f*q), 0, -sin(f*1.27*q)))*amp*math.exp(-d*q)
def camera(t):
    s = story(t); live = 1-ss((s-R1)/.1); hand_ = V((.030*sin(5.1*t)+.012*sin(11.3*t+1), 0, .022*sin(6.7*t+.4)+.008*sin(13.1*t)))*live
    eye_ = E(s, (HIT1-.06, EYE0), (HIT1+.05, EYE0+V((.03, .22, -.16)), 'o'), (HIT1+.40, EYE0+V((-.05, .05, -.22))), (HIT2, EYE0+V((-.05, .10, -.30))), (STOP, EYE1, 's'))
    sl = E(s, (.0, -.50), (TOSS, -.47), (HIT1, -.50), (HIT1+.26, -.190, 'o'), (B2, -.160), (HIT2, -.125), (HIT2+.05, -.125), (R1, -.25), (STOP, -.425, 'i')); xa = E(s, (.2, .10), (HIT1, .05), (HIT1+.3, .055), (HIT2, .050), (STOP, .03))
    lens = E(s, (0, 54.), (HIT1, 56.), (HIT1+.34, 92., 'o'), (B2, 100.), (HIT2, 112.), (HIT2+.06, 104.), (R1, 72.), (STOP, 64.)); lens *= 1+.07*clamp((t-HIT2)/.03)*math.exp(-9*max(t-HIT2, 0))
    fwd = V((xa, 1, sl)).normalized(); rec = 0 if t < STOPF else math.exp(-9*(t-STOPF))*cos(24*(t-STOPF)); eye_ = eye_+fwd*.13*rec+hand_+shake(t, HIT1, .035, 62, 15)+shake(t, HIT2, .07, 66, 13)+shake(t, STOPF, .055, 58, 10)
    roll = .010*sin(3.1*t)*live+.045*math.exp(-9*max(t-STOPF, 0))*sin(40*(t-STOPF))*(t > STOPF)+.02*math.exp(-12*max(t-HIT2, 0))*(t > HIT2)
    return eye_, fwd, lens, roll
def limb(a, h, reach, pole, r0, r1, m):
    """Two bones of one length: the elbow goes towards `pole`; the arm only stretches when the blow asks for it."""
    d = h-a; n = max(d.length, 1e-3); u = d/n; q = pole-u*pole.dot(u); q.normalize(); half = max(reach/2, n/2*1.003); e = (a+h)/2+q*math.sqrt(half*half-n*n/4); c = e+((a+h)/2-e)*-.25
    tube(bow(a, c, h, 26), 1, m, lambda k: r0+(r1-r0)*k); return (h-c).normalized()
def cuff(h, d, m=None, r_=.118): tube([h-d*.27, h-d*.16], r_, m or BLACK)
def glow_mat():
    m = bpy.data.materials.new('glow'); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); N = lambda q: n.nodes.new('ShaderNode'+q); L_ = n.links.new; out, ad, tr_, em, tc_, gr, pw, mu = N('OutputMaterial'), N('AddShader'), N('BsdfTransparent'), N('Emission'), N('TexCoord'), N('TexGradient'), N('Math'), N('Math')
    gr.gradient_type = 'SPHERICAL'; L_(tc_.outputs['Object'], gr.inputs[0]); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.6; L_(gr.outputs[1], pw.inputs[0]); mu.operation = 'MULTIPLY'; L_(pw.outputs[0], mu.inputs[0]); L_(mu.outputs[0], em.inputs[1]); em.inputs[0].default_value = rgb('FFB4DA')
    L_(tr_.outputs[0], ad.inputs[0]); L_(em.outputs[0], ad.inputs[1]); L_(ad.outputs[0], out.inputs[0]); m.surface_render_method = 'BLENDED'; return m, mu.inputs[1]
GLOW, GLOWK = glow_mat(); gp = bpy.data.meshes.new('gp'); gp.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); gp.materials.append(GLOW); gp.use_fake_user = True
def star(c, ax, g, big, seed=1):
    """The crack of the blow: a burst of light behind the ball, and a ring of air."""
    k = (1-g)**1.6; GLOWK.default_value = 2.6*k; o = bpy.data.objects.new('glow', gp); COL.objects.link(o); o.visible_shadow = False; z_ = .5+1.5*big*(.5+.5*g); o.matrix_world = M.Translation(c+ax[2]*(.95 if big > 1 else .30)) @ M((ax[0], ax[1], -ax[2])).transposed().to_4x4() @ M.Scale(z_, 4)
    a_ = RB*1.3+.85*big*(1-(1-g)**2.5); tube([c+(ax[0]*cos(2*pi*i/60)+ax[1]*sin(2*pi*i/60))*a_ for i in range(61)], .026*(1-g)+.001, mat('ray0', 'FFFFFF', .5, 3))
def player(s, t, B):
    """The mascot. Waits on his toes, winds up very low with the racket far behind, then legs, hips, shoulder and arm go one after the other."""
    idle = 1-ss((s-.95)/.2); hop = abs(sin(2*pi*1.55*s))*.07*idle; A1, A2 = 1.44, 1.585
    yaw = E(s, (1.00, .16), (A1, .98, 'o'), (A2, 1.08), (HIT2, .05, 'i'), (HIT2+.11, -.62, 'o'), (HIT2+.50, -.30)); dz = E(s, (.98, .26), (1.10, .36), (A1, -.12, 'o'), (A2, -.19), (HIT2, .46, 'i'), (HIT2+.10, .78, 'o'), (HIT2+.30, .16, 'i'), (HIT2+.50, .30))+hop
    dx = E(s, (1.0, .0), (1.15, .18), (A1, .42, 'o'), (A2, .46), (HIT2, .12, 'i'), (HIT2+.14, -.28, 'o'), (HIT2+.6, -.15)); dy = E(s, (1.0, 1.55), (A1, 1.80, 'o'), (A2, 1.84), (HIT2, 1.28, 'i'), (HIT2+.14, .95, 'o'), (HIT2+.6, 1.15))
    roll = E(s, (1.0, 0), (A1, .20, 'o'), (A2, .23), (HIT2, -.06, 'i'), (HIT2+.12, -.24, 'o'), (HIT2+.5, -.08)); lean = E(s, (1.0, .07), (A1, .16, 'o'), (HIT2, .05, 'i'), (HIT2+.12, .20, 'o'), (HIT2+.5, .08))
    sq = E(s, (.98, 1.), (1.10, 1.03), (A1, .90, 'o'), (A2, .87), (HIT2, 1.13, 'i'), (HIT2+.12, 1.06, 'o'), (HIT2+.30, .93), (HIT2+.5, 1.))-.35*hop
    base = V((0, 0, LEG)); X_ = M.Translation(V((dx, dy, dz))) @ M.Translation(base) @ M.Rotation(roll, 4, 'Y') @ M.Rotation(lean, 4, 'X') @ M.Rotation(yaw, 4, 'Z') @ M.Diagonal((1/math.sqrt(sq), 1, sq, 1)) @ M.Translation(-base); L = lambda x, y, d=0.: X_ @ P(x, y, d)
    for o in MARK: o.matrix_world = X_ @ M.Translation(P(0, 0)) @ M.Rotation(pi/2, 4, 'X')
    hold = set(bpy.data.objects); f = -.27; to = X_.inverted() @ B-P(1120, 520); q = max(-to.y, .9); look = (clamp(to.x/q, -.75, .75), clamp(to.z/q-.05, -.65, .65))
    fierce = E(s, (.9, .55), (1.3, 1.), (HIT2, 1.), (HIT2+.6, .35)); lid = E(s, (.9, .30), (1.3, .36), (A2, .40), (HIT2, .08, 'i'), (HIT2+.3, .12), (HIT2+.6, .28)); tl = .14-.42*fierce; lo_ = 66*fierce
    eye(P(985, 505, -.10), .28, look, lid, -tl); eye(P(1262, 535, -.12), .28, look, lid, tl)
    brow(P(840, 330-20*fierce, -.33), P(960, 235+30*fierce, -.38), P(1090, 315+lo_, -.33), .058); brow(P(1180, 300+lo_, -.33), P(1310, 200+.4*lo_, -.38), P(1440, 275-.3*lo_, -.33), .058)
    yell = E(s, (HIT2-.05, 0), (HIT2, 1, 'i'), (HIT2+.28, .9), (HIT2+.45, 0))
    if yell > .15: grin(P(1262, 800, f), .31, .36*yell)
    else: k = ss((s-HIT2)/.4); lips(P(1090, 885-20*k, f), P(1260, 872+110*k, f-.02), P(1430, 850-10*k, f))
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-hold: o.matrix_world = X_ @ o.matrix_world
    n2 = V((-.10, -.86, -.50)).normalized(); u2 = V((.86, -.10, .30)).normalized(); hh = C2-n2*(RB+.045)-u2*.68; m_ = HIT2+.055
    hR = E(s, (1.0, V((1.75, .75, 1.85))), (1.2, V((2.05, 1.5, 1.9))), (A1, V((2.22, 2.85, .98)), 'o'), (A2, V((2.16, 3.02, .78))), (HIT2, hh, 'i'), (m_, V((1.30, -.30, 2.85)), 'l'), (HIT2+.14, V((.45, .05, 3.62)), 'o'), (HIT2+.26, V((.30, .15, 3.60))), (HIT2+.62, V((1.35, .35, 2.15))))
    u_ = E(s, (1.0, V((.25, -.45, .85))), (1.2, V((.7, .1, .6))), (A1, V((.84, .35, -.42)), 'o'), (A2, V((.76, .45, -.55))), (HIT2, u2, 'i'), (m_, V((.25, -.42, .87)), 'l'), (HIT2+.14, V((-.72, .10, .62)), 'o'), (HIT2+.26, V((-.78, .15, .50))), (HIT2+.62, V((.20, -.35, .9))))
    fc = E(s, (1.0, V((-.2, -.9, .3))), (A1, V((-.15, -.80, -.55)), 'o'), (HIT2, n2, 'i'), (m_, V((-.55, -.55, -.60)), 'l'), (HIT2+.14, V((-.45, -.75, -.48)), 'o'), (HIT2+.62, V((-.2, -.9, .3))))
    hL = E(s, (1.0, V((-1.45, .70, 2.05))), (A1, V((-.25, .30, 1.72)), 'o'), (A2, V((-.15, .25, 1.78))), (HIT2, V((-1.35, .55, 2.0)), 'i'), (HIT2+.14, V((-1.95, 1.35, 1.95)), 'o'), (HIT2+.62, V((-1.45, .60, 2.0))))
    dR = limb(L(1560, 1090), hR, 1.75, V((.5, .4, -.8)), .115, .085, FLAT); cuff(hR, dR); mr = racket(hR, u_, -fc); inst(GRIP, mr)
    dL = limb(L(560, 850), hL, 1.75, V((-.5, .2, -.8)), .115, .085, FLAT); cuff(hL, dL); inst(FIST if s > A2 else OPEN, M.Translation(hL) @ frame_of(dL, V((0, -.5, .8))).to_4x4())
    air = ss((dz-.46)/.3)
    for e, a_, fx, fy in ((-1, L(900, 1480), -.88, 1.25), (1, L(1230, 1440), 1.12, 1.95)):
        sl = ss((s-1.02)/.25); x = (fx*.72)*(1-sl)+fx*sl; go = ss((s-HIT2+.03)/.16); ft = V((x-.55*go*(e > 0), fy-(.75*go if e > 0 else .1*go), .10+.34*air*(1 if e > 0 else .6)+hop*.9)); kn = V((e*.55, -.9, .15)); limb(a_, ft+V((0, 0, .12)), 1.12, kn, .125, .10, FLAT)
        tube([ft+V((0, 0, .13)), ft+V((0, 0, .30))], .145, GL); ball(.21, BLACK, ft+V((e*.06, -.10, .03)), (1.05, 1.5, .64)); ball(.215, GL, ft+V((e*.06, -.10, -.045)), (1.1, 1.55, .36)); tube([ft+V((e*.06-.14, -.24, .12)), ft+V((e*.06+.14, -.24, .12))], .024, FLAT)
def us(s, C, q3):
    """Our own hands: the palm that tosses, the racket that cuts under the ball, then goes back down."""
    if s < 1.02:
        c = V((HX-.03, HY, palm_z(s)+.02))+V((-.9, -.5, 0))*ss((s-TOSS-.10)/.35); d = V((.80, .42, .22)).normalized(); inst(OPEN, M.Translation(c) @ frame_of(V((1, .35, 0)), V((0, 0, 1))).to_4x4() @ M.Scale(1.05, 4)); cuff(c-V((.03, .01, .02)), d, FLAT, .125); tube([c-d*(.18+.25*i) for i in range(7)], 1, mat('sleeve', '15111A', .7, 0, .05), lambda k: .105+.06*k)
    if s < 1.9:
        n_ = V((-.25, .62, .74)).normalized(); u2 = V((-.93, .10, -.05)).normalized(); hit = V((HX, HY, ZR))-n_*(RB+.05)-u2*.68
        h = E(s, (.30, V((1.22, HY+.05, 1.55))), (.84, V((1.50, HY-.35, 2.28))), (HIT1, hit, 'i'), (HIT1+.10, V((.20, HY+.55, 1.20)), 'o'), (HIT1+.42, V((.75, HY+.1, .75)))); u_ = E(s, (.30, V((-.45, .25, .85))), (.84, V((-.35, -.05, .93))), (HIT1, u2, 'i'), (HIT1+.10, V((-.80, .55, .15)), 'o'), (HIT1+.42, V((-.3, .4, .8)))); n2 = E(s, (.30, V((-.2, .9, -.2))), (.84, V((-.35, .8, .3))), (HIT1, n_, 'i'), (HIT1+.10, V((-.1, .3, .95)), 'o'))
        m = racket(h, u_, n2); inst(GRIP, m); d = (h-V((1.35, HY-2.0, 1.0))).normalized(); cuff(h, d, FLAT, .125); tube([h-d*(.20+.25*i) for i in range(7)], 1, mat('sleeve', '15111A', .7, 0, .05), lambda k: .105+.06*k)
def frame(t):
    for o in set(bpy.data.objects)-keep2: bpy.data.objects.remove(o)
    s = story(t); eye_, fwd, CAM.data.lens, roll = camera(t); rot = fwd.to_track_quat('-Z', 'Y').to_matrix() @ M.Rotation(roll, 3, 'Z'); C = M.Translation(eye_) @ rot.to_4x4(); CAM.matrix_world = C; ax = [rot @ V(q) for q in ((1, 0, 0), (0, 1, 0), (0, 0, -1))]
    B = flight(s); u = clamp((t-STOPF)/(SET-STOPF)); th = -2*pi*1.25*(1-u)**2.4-.05*math.exp(-6*max(t-SET+.12, 0))*sin(22*(t-SET+.12))*(t > SET-.12) if t > STOPF else (-2*pi*1.25-2*pi*11*(STOP-s) if s > HIT2 else 2*pi*7*max(s-HIT1, 0)+.5)
    BALL.matrix_world = M.Translation(B) @ rot.to_4x4() @ M.Rotation(-pi/2, 4, 'X') @ M.Rotation(th, 4, 'X')
    sq_ = 0 if not HIT2 <= t <= HIT2+HOLD else .22
    if sq_: BALL.matrix_world = M.Translation(B) @ V((-.1, -.86, -.5)).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ M.Diagonal((1+sq_/2, 1+sq_/2, 1-sq_, 1)) @ M.Rotation(.5, 4, 'X')
    player(s, t, B); us(s, C, rot)
    if s > HIT2+.01 and t < STOPF+.12:       # the trail of the mark, as long as the blow is hard
        fade = 1-ss((t-STOPF)/.12)
        for off, long, wd in ((0, .13, .20), (.17, .085, .07), (-.17, .10, .07)):
            pts = [flight(max(HIT2, s-.004-long*i/29))+ax[1]*off*(1-.75*i/29)+ax[2]*.08 for i in range(30)]
            if (pts[0]-pts[-1]).length > .05: tube(pts, wd*fade+.001, mat('streak', 'E22289', .5, 1.6), lambda u: max(1-u, .02)**.9)
    for tb_, pb, big in ((B1, PA, .5), (B2, PB, .5), (R1, PR, 1.3)):
        q = (s-tb_)/(.15+.05*big)
        if 0 <= q < 1: a_ = .16+.65*big*(1-(1-q)**2); tube([V((pb.x+a_*cos(2*pi*i/60), pb.y+a_*sin(2*pi*i/60), TZ+.02)) for i in range(61)], .028*(1-q)+.001, mat('ring', 'FFFFFF', .5, 2))
    if HIT1 <= s < HIT1+.10: star(V((HX, HY, ZR)), ax, (s-HIT1)/.10, .35, 2)
    if HIT2 <= t < HIT2+HOLD+.12: star(C2, ax, clamp((t-HIT2)/(HOLD+.12)), 1.15, 5)
    fl = 1 if HIT2 <= t < HIT2+HOLD else math.exp(-14*(t-HIT2-HOLD)) if t >= HIT2+HOLD else 0; fl2 = math.exp(-7*(t-STOPF)) if t >= STOPF else 0
    WALLG.energy = 2600*(1+3.2*fl+2.2*fl2)
    for i_, k_b in BEAMS: i_.default_value = k_b*(1+1.6*fl+1.1*fl2)
    S.view_settings.exposure = .1+.18*fl+.12*fl2
    d = CAM.data.dof; d.use_dof = True; near_ = ss((s-HIT1+.05)/.22); d.focus_distance = max((B-eye_).dot(ax[2]), .3) if s < HIT1-.05 else max(-(C.inverted() @ B).z-RB*.8, .25) if s >= STOP-.001 else (1-near_)*2.4+near_*14.5 if s < HIT2 else E(s, (HIT2, 14.5), (STOP, .74, 's')); d.aperture_fstop = E(s, (HIT1, 4.), (HIT1+.25, 1.5), (HIT2, 1.5), (R1, 3.), (STOP, 5.))
r.resolution_y = W*16//9//2*2; r.image_settings.color_mode = 'RGB'; CAM.data.clip_start = .05; NM = int(os.environ.get('MOMENTS', 16))
S.eevee.shadow_ray_count = 2; S.eevee.shadow_step_count = 12
def shot(path): r.filepath = path; bpy.ops.render.render(write_still=True)
def busy(t): return NM*4//3 if HIT2-.16 < t < STOPF+.05 else NM if TOSS-.10 < t < SET+.02 else max(NM//3, 1)
for fr in FR:
    t = fr/30+.12; n = 1 if t > SET+.15 else busy(t); S.eevee.taa_render_samples = max(SPP//n, 3) if n > 1 else SPP
    if n == 1: frame(t); shot(f'{OUT}/f{fr:04d}.png'); continue
    # every moment is drawn a few pixels aside in a slightly wider picture, then put back: the grain of the shadows never falls twice in the same place
    acc = 0; PAD = 32; w0, h0 = r.resolution_x, r.resolution_y; k_ = w0/(w0+2*PAD); rn = random.Random(fr)
    for i in range(n):
        frame(max(t+((i+.5)/n-.5)*.55/30, 0)); c_ = CAM.data; c_.lens *= k_; c_.dof.aperture_fstop *= k_; sx, sy = rn.randint(-PAD, PAD), rn.randint(-PAD, PAD); r.resolution_x, r.resolution_y = w0+2*PAD, h0+2*PAD; c_.shift_x, c_.shift_y = sx/r.resolution_x, sy/r.resolution_x
        q = f'{OUT}/_{fr}_{i}.png'; shot(q); im_ = bpy.data.images.load(q); a = np.empty(im_.size[0]*im_.size[1]*4, np.float32); im_.pixels.foreach_get(a); bpy.data.images.remove(im_); os.remove(q)
        a = a.reshape(h0+2*PAD, w0+2*PAD, 4)[PAD-sy:PAD-sy+h0, PAD-sx:PAD-sx+w0]; acc = acc+a**2.2/n
    r.resolution_x, r.resolution_y = w0, h0; CAM.data.shift_x = CAM.data.shift_y = 0
    o_ = bpy.data.images.new('o', w0, h0); o_.pixels.foreach_set((acc**(1/2.2)).astype(np.float32).ravel()); o_.filepath_raw = f'{OUT}/f{fr:04d}.png'; o_.file_format = 'PNG'; o_.save(); bpy.data.images.remove(o_)
