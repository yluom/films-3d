"""Four versions of mascot 4: the official mark stays whole (outline, colours, ball, trail). blender -b --factory-startup -P variantes.py -- OUT WIDTH SAMPLES A,B,C,D"""
s_ = open('protos.py').read().split("for num in [int(p)")[0]; exec(s_)
TR.hide_render = True
for o in keep:
    if o.name.startswith('mark'): o.hide_render = True
def skin(name, rough, coat, metal=0., sheen=0.):
    m = PINK.copy(); m.name = name; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Metallic'].default_value = metal; b.inputs['Sheen Weight'].default_value = sheen; return m
def mark(deep, bev, m):
    """The whole mark: two pink pieces, the black line, the trail and the ball, all where the official logo has them."""
    relief([fair(l, 6, 2.2) for l in loops], deep, bev, m); relief([fair(body, 7)], deep*.45, .02, BLACK)
    t = relief([fair(t, 5, 1.2) for t in trail], .05, .008, mat('tr', 'D41479', .4, .25)); t.location = P(0, 0, -deep-.10); ball(.28, WHITE, P(2064, 468, -deep-.02))
def dressed(limb, cuff, shoe, f):
    g = globals(); old = g['FLAT'], g['GLOVE'], g['BLACK']; g['FLAT'], g['GLOVE'], g['BLACK'] = limb, cuff, shoe; f(); g['FLAT'], g['GLOVE'], g['BLACK'] = old
def dot(x, y, d, sc, m): return ball(1, m, P(x, y, d), sc)
def legs(l, r_): leg(P(900, 1490), l, V((-.12, -.1, .02)), -1); leg(P(1230, 1450), r_, V((.12, -.1, .02)), 1)
for v_ in POSES:
    for o in set(bpy.data.objects)-keep: bpy.data.objects.remove(o)
    if v_ == 'A':    # the sly one: shiny plastic, half shut eyes, eyebrow up, racket ready
        mark(.25, .085, skin('gloss', .28, .6)); f = -.27
        eye(P(985, 505, -.10), .28, (.55, .06), .40, -.14); eye(P(1262, 535, -.12), .28, (.55, .06), .40, .14)
        brow(P(840, 330, -.33), P(960, 235, -.38), P(1090, 315, -.33), .055); brow(P(1180, 290, -.33), P(1310, 150, -.38), P(1440, 265, -.33), .055)
        lips(P(1080, 850, f), P(1260, 985, f-.02), P(1430, 830, f)); lips(P(1400, 800, f), P(1445, 815, f), P(1460, 870, f))
        hR, hL = P(1900, 1190, -.25), P(330, 1010, -.35); arm(P(1560, 1090), hR, V((.10, -.1, -.28))); arm(P(560, 850), hL, V((-.22, -.1, .20))); fist(hL)
        u = V((.62, -.1, 1)); racket(hR, u, V((-.35, -1, .1))); hand(hR, u.normalized()); legs(V((-.50, -.05, .10)), V((.52, -.05, .10)))
    if v_ == 'B':    # the champion: matt rubber, the face lower down so that the loop stays empty like a quiff, arms in the air
        m = skin('matt', .75, 0, 0, .25); mark(.30, .11, m); f = -.32; FL = mat('mlimb', 'D41479', .75, 0, 0)
        eye(P(1105, 818, -.24), .215, (.10, .10), .10, .12); eye(P(1375, 905, -.24), .215, (.10, .10), .10, -.12)
        brow(P(985, 672, f-.06), P(1090, 640, f-.1), P(1205, 735, f-.06), .05); brow(P(1290, 770, f-.06), P(1410, 740, f-.1), P(1490, 810, f-.06), .05)
        grin(P(985, 1215, f), .42, .40); dot(985, 1365, f-.02, (.20, .03, .085), mat('tg', 'FF7FB4', .4))
        def go():
            hR, hL = P(1930, 800, -.2), P(215, 520, -.3); arm(P(1560, 1060), hR, V((.28, -.1, -.30)), .12); arm(P(560, 850), hL, V((-.30, -.1, -.25)), .12); fist(hR); fist(hL); legs(V((-.62, -.05, .10)), V((.64, -.05, .10)))
        dressed(FL, GLOVE, GLOVE, go)
    if v_ == 'C':    # the old cartoon: thin badge, white rubber hoses, pie eyes, big pink shoes, dancing
        mark(.14, .035, skin('satin', .45, .2)); f = -.16
        for x, y in ((1000, 515), (1215, 540)):
            dot(x, y, -.05, (.185, .10, .30), WHITE); q = P(x+22, y+22, -.145); c_ = [(0, 0)]+[(.105*cos(a), .185*sin(a)) for a in [math.radians(65+(310)*i/40) for i in range(41)]]
            p = slabs(c_, .012, BLACK, 0, .002); p.location = q
        lips(P(1020, 800, f), P(1230, 1040, f-.02), P(1450, 850, f)); lips(P(1000, 830, f), P(1005, 795, f), P(1045, 775, f)); lips(P(1420, 825, f), P(1470, 830, f), P(1475, 880, f))
        SH = mat('shoe', 'D41479', .25, 0, 1)
        def go():
            hR, hL = P(1880, 870, -.3), P(300, 690, -.35); arm(P(1565, 1090), hR, V((.30, -.1, -.34)), .06); arm(P(545, 860), hL, V((-.05, -.1, -.42)), .06)
            globals()['GLOVE'] = mat('gl', 'FFFFFF', .5); hand(hR); tube([hR, hR+V((.13, -.03, .28))],   .055, GLOVE); ball(.062, GLOVE, hR+V((.13, -.03, .28))); fist(hL)
            globals()['GLOVE'] = mat('sole', 'FFFFFF', .5); leg(P(900, 1500), V((-.42, -.05, .10)), V((-.22, -.1, .06)), -1); leg(P(1230, 1450), V((.86, -.2, .48)), V((.02, -.1, -.24)), 1)
        dressed(mat('hose', 'FFFFFF', .35), GLOVE, SH, go)
    if v_ == 'D':    # the party one: a fat shiny balloon, a wink, the tongue out, a small hat
        mark(.36, .15, skin('foil', .16, 1., .08)); f = -.385
        eye(P(985, 505, -.18), .29, (.45, .15), .05, -.05); dot(1262, 535, -.18, (.29, .24, .29), FLAT); tube(bow(P(1140, 560, -.70), P(1262, 440, -.80), P(1385, 560, -.70)), .038, BLACK)
        brow(P(840, 310, -.42), P(960, 205, -.47), P(1090, 295, -.42), .05); brow(P(1180, 330, -.42), P(1300, 270, -.47), P(1420, 340, -.42), .05)
        grin(P(1255, 850, f), .34, .30); dot(1290, 985, f-.04, (.13, .05, .17), mat('tg', 'FF7FB4', .35))
        ax = V((-.42, -.05, 1)).normalized(); b0 = P(900, 75, .12); HM = mat('hat', 'FFFFFF', .5)
        bpy.ops.mesh.primitive_cone_add(radius1=.36, depth=.85, vertices=96); h_ = bpy.context.object; h_.data.materials.append(HM); h_.matrix_world = M.Translation(b0+ax*.34) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        for p in h_.data.polygons: p.use_smooth = False
        ball(.12, FLAT, b0+ax*.80); mh = h_.matrix_world
        for z in (-.24, .0, .2): w_ = .36*(.425-z)/.85; tube([mh @ V((w_*cos(a), w_*sin(a), z+.05*sin(6*a))) for a in [2*pi*i/60 for i in range(61)]], .035, FLAT)
        hR, hL = P(1880, 1230, -.45), P(300, 560, -.3); arm(P(1560, 1090), hR, V((.12, -.1, -.26)), .10); arm(P(560, 850), hL, V((-.25, -.1, -.22)), .10); fist(hL)
        u = V((.9, -.1, .8)); racket(hR, u, V((-.35, -1, .1))); hand(hR, u.normalized()); legs(V((-.50, -.05, .10)), V((.52, -.05, .10)))
        import random; R_ = random.Random(4); pm = [FLAT, GLOVE, mat('pp', 'F48CC0', .5)]
        for i in range(46):
            bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.scale = (.10, .065, 1); o.rotation_euler = [R_.uniform(0, 6) for _ in '123']; o.location = (R_.uniform(-3, 3.4), R_.uniform(.9, 2.6), R_.uniform(1.4, 5)); o.data.materials.append(pm[i % 3])
    bpy.ops.mesh.primitive_cylinder_add(radius=.13, depth=.005, vertices=96); d = bpy.context.object; d.data.materials.append(mat('disc', 'FFFFFF', 1, .9, 0)); d.parent = CAM; d.location = (-.66, .66, -2.9)
    word('4'+v_, .135, mat('num', 'D41479', 1, .5, 0), (-.66, .66, -2.89), .001, CAM); CAM.data.dof.use_dof = False
    r.filepath = f'{OUT}/4{v_}.png'; bpy.ops.render.render(write_still=True)
