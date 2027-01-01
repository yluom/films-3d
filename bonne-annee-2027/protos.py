"""Three other mascots, same light and framing as bonhomme.py. blender -b --factory-startup -P protos.py -- OUT WIDTH SAMPLES 1,2,3,4   (4 is the first one)"""
import os
src = open('bonhomme.py').read(); head, tail = src.split("for pose in POSES:\n"); exec(head)
# the whole official mark as a picture with transparency, for the bellies and the handles
tr = np.clip(sum(fill(t) for t in trail), 0, 1); gr = np.clip(fill(groove), 0, 1)*inside; Y, X = np.mgrid[:TH, :TW]; rr = np.hypot(X-1032, Y-234)
bl = np.clip(71-rr, 0, 1); sh = np.clip(66-np.hypot(X-1024, Y-226), 0, 1)
def emblem(ballrim):
    q = np.zeros((TH, TW, 4), np.float32); q[..., :3] = px[..., :3]; q[..., :3][tr > .5] = rgb('D41479')[:3]; q[..., :3][gr > .5] = rgb('0A0A0A')[:3]
    q[bl > 0, :3] = rgb(ballrim)[:3]; q[sh > .5, :3] = 1; q[..., 3] = np.clip(blur(np.maximum.reduce([inside, tr, bl]), 1), 0, 1)
    i = bpy.data.images.new('e', TW, TH, alpha=True, float_buffer=True); i.colorspace_settings.name = 'Linear Rec.709'; i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(q[::-1].ravel()); i.update(); i.pack(); return i
def badge(name, base, at, wide, img, rough=.3, coat=.5, sc=(1, 1)):
    """`base` with the mark laid flat on the front, its middle at `at` (object x, z), `wide` across."""
    m = mat(name, base, rough, 0, coat); n = m.node_tree; b = next(k for k in n.nodes if k.type == 'BSDF_PRINCIPLED')
    c, p, t, x = [n.nodes.new('ShaderNode'+k) for k in ('TexCoord', 'Mapping', 'TexImage', 'Mix')]; t.image = img; t.extension = 'CLIP'; x.data_type = 'RGBA'
    tall = wide*TH/TW; p.inputs['Rotation'].default_value = (-pi/2, 0, 0); p.inputs['Scale'].default_value = (1/wide, 1, 1/tall)
    # picture u = (x-at.x)/wide+.5, v = (z-at.z)/tall+.5
    s, o = n.nodes.new('ShaderNodeSeparateXYZ'), n.nodes.new('ShaderNodeCombineXYZ'); n.links.new(c.outputs['Object'], s.inputs[0])
    for k, w_, a_, out in (('X', wide, at[0], 'X'), ('Z', tall, at[1], 'Y')):
        u = n.nodes.new('ShaderNodeMath'); u.operation = 'MULTIPLY_ADD'; u.inputs[1].default_value = 1/w_; u.inputs[2].default_value = .5-a_/w_; n.links.new(s.outputs[k], u.inputs[0]); n.links.new(u.outputs[0], o.inputs[out])
    n.nodes.remove(p); n.links.new(o.outputs[0], t.inputs[0]); cs = [k for k in x.inputs if k.type == 'RGBA']; cs[0].default_value = rgb(base); n.links.new(t.outputs['Color'], cs[1]); n.links.new(t.outputs['Alpha'], x.inputs[0])
    n.links.new(next(k for k in x.outputs if k.type == 'RGBA'), b.inputs['Base Color']); return m
ONWHITE, ONBLACK = emblem('8E86A6'), emblem('B9B2D2')
def zone(r_, m, c, z0, z1, sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=96, radius=r_); o = bpy.context.object; b = bmesh.new(); b.from_mesh(o.data)
    bmesh.ops.delete(b, geom=[x for x in b.verts if not z0*r_ <= x.co.z <= z1*r_], context='VERTS'); b.to_mesh(o.data)
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(m); o.location = c; o.scale = sc; k = o.modifiers.new('s', 'SOLIDIFY'); k.thickness = .06; k.offset = 1; return o
def brow(a, b_, c, t=.055): tube(bow(V(a), V(b_), V(c)), t, BLACK)
def lips(a, b_, c): tube(bow(V(a), V(b_), V(c)), .035, BLACK)
def fist(h): hand(h); [ball(.066, GLOVE, h+V((.15*sin(a), -.02, .17*cos(a)))) for a in (-.75, -.1, .55)]
def slabs(p, th, mt, y, bev=.02):
    cu = bpy.data.curves.new('sl', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = th; cu.bevel_depth = bev; cu.bevel_resolution = 5; s = cu.splines.new('POLY'); s.points.add(len(p)-1); s.use_cyclic_u = True; s.use_smooth = True
    for q, (x, z) in zip(s.points, p): q.co = (x, z, 0, 1)
    o = obj('sl', cu, mt); o.location = (0, y, 0); o.rotation_euler = (pi/2, 0, 0); return o
FONTB = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
mont = [p for d in ('/Library/Fonts', os.path.expanduser('~/Library/Fonts')) if os.path.isdir(d) for p in [os.path.join(d, f) for f in os.listdir(d)] if 'montserrat' in p.lower() and 'extrabold' in p.lower() and 'italic' not in p.lower() and p.lower().endswith(('ttf', 'otf'))]
FNT = bpy.data.fonts.load(mont[0] if mont else FONTB); print('font', FNT.name)
def word(s_, size, m, loc, ext=.02, par=None):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s_; c.font = FNT; c.size = size; c.extrude = ext; c.align_x = 'CENTER'; c.align_y = 'CENTER'; o = obj('t', c, m); o.location = loc
    if par: o.parent = par
    else: o.rotation_euler = (pi/2, 0, 0)
    return o
aim = V((.34, 0, 1.92)); eye_ = V((-.9, -10.6, 2.3)); CAM.location = eye_; CAM.rotation_euler = (aim-eye_).to_track_quat('-Z', 'Y').to_euler(); CAM.data.dof.focus_distance = (aim-eye_).length-.3
LINES = tail.split("    aim = V(")[0]
CELL = mat('cell', 'FFFFFF', .3, 0, .6); GREY = mat('seam', 'D9D4E2', .5)
for num in [int(p) for p in POSES]:
    for o in set(bpy.data.objects)-keep: bpy.data.objects.remove(o)
    TR.hide_render = num != 4
    for o in keep:
        if o.name.startswith('mark') and o is not TR: o.hide_render = num not in (3, 4)
    for o in keep:
        if o.name.startswith('mark') and o is not TR: o.location = P(0, 0); o.scale = (1, 1, 1)
    if num == 4:
        pose = 'logo'; exec('if 1:\n'+LINES.split('bpy.data.objects.remove(o)\n', 1)[1])
    if num == 1:   # the ball: round, happy, all energy
        c = V((.05, 0, 1.92)); R = 1.3; o = ball(R, badge('belly', 'FFFFFF', (.08, -.70), 1.12, ONWHITE, .3), c)
        zone(R*1.005, FLAT, c, .60, .80); knot = c+V((R*.80, .1, R*.62))   # headband and its two ends
        for a in (-.25, .35): tube(bow(knot, knot+V((.28, .1, .12+a*.4)), knot+V((.52, .1, a))), .07, FLAT, lambda u: 1+.5*u)
        eye(c+V((-.34, -1.06, .42)), .31, (.35, .08), .27, -.05); eye(c+V((.36, -1.06, .44)), .35, (.35, .08), .27, .05)
        brow(c+V((-.60, -1.15, .80)), c+V((-.38, -1.30, .98)), c+V((-.14, -1.18, .82)), .045); brow(c+V((.18, -1.18, .88)), c+V((.42, -1.30, 1.06)), c+V((.66, -1.12, .84)), .045)
        grin(c+V((.03, -1.335, .09)), .31, .25); [ball(.10, mat('ch', 'FF8FC4', .6), c+V((e*.74, -1.04, .02)), (1, .3, .7)) for e in (-1, 1)]
        hR = V((1.98, -.35, 2.5)); hL = V((-1.68, -.3, 3.05)); arm(c+V((1.2, 0, -.15)), hR, V((.15, -.1, -.30))); arm(c+V((-1.2, 0, .0)), hL, V((-.22, -.1, -.22))); fist(hL)
        u = V((.38, -.1, 1)); racket(hR, u, V((-.45, -1, .1))); hand(hR, u.normalized())
        leg(c+V((-.45, 0, -1.15)), V((-.55, -.05, .10)), V((-.10, -.1, 0)), -1); leg(c+V((.45, 0, -1.15)), V((.65, -.05, .10)), V((.10, -.1, 0)), 1)
    if num == 2:   # the racket: tall, cool, sure of winning
        cz, R = 2.95, 1.0; n = 90; a0 = .42; e = [(R*.96*sin(t), cz-R*cos(t)) for t in [a0+(2*pi-2*a0)*i/n for i in range(n+1)]]; wd = .33
        neck = lambda s_: [(s_*(wd+(R*.96*sin(a0)-wd)*k*k), 1.78+(cz-R*cos(a0)-1.78)*k) for k in [i/8 for i in range(8)]]
        slabs(neck(1)+e+neck(-1)[::-1]+[(-wd, .72), (wd, .72)], .10, WOOD, 0, .04)
        rb = [(x*.955, cz+(z-cz)*.955) for x, z in e if z > 2.13]; slabs(rb, .03, mat('rubP', 'D41479', .5, 0, .15), -.17); slabs(rb, .03, RUB, .17)
        bpy.ops.mesh.primitive_cube_add(size=1); g = bpy.context.object; g.location = (0, 0, 1.24); g.scale = (.86, .50, 1.14); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); k = g.modifiers.new('b', 'BEVEL'); k.width = .16; k.segments = 10
        for p in g.data.polygons: p.use_smooth = True
        g.data.materials.append(badge('grip', '0A0A0A', (0, .05), .74, ONBLACK, .4, .3))
        for z in (1.76, .72): bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z)); g = bpy.context.object; g.scale = (.90, .54, .07); g.data.materials.append(FLAT); k = g.modifiers.new('b', 'BEVEL'); k.width = .03; k.segments = 4
        F2 = -.24; eye(V((-.34, F2, 3.12)), .30, (.5, .02), .47, -.10); eye(V((.34, F2, 3.12)), .30, (.5, .02), .47, .10)
        brow((-.66, F2-.27, 3.44), (-.36, F2-.34, 3.56), (-.08, F2-.30, 3.40), .065); brow((.08, F2-.30, 3.50), (.36, F2-.34, 3.78), (.66, F2-.27, 3.62), .065)
        lips((-.26, F2, 2.56), (.12, F2-.02, 2.42), (.42, F2, 2.72)); lips((.37, F2, 2.78), (.46, F2, 2.72), (.47, F2, 2.64))
        hL = V((-.80, -.30, 1.0)); hR = V((1.45, -.35, 2.05)); arm(V((-.40, 0, 1.58)), hL, V((-.58, -.05, .12))); arm(V((.40, 0, 1.58)), hR, V((.22, -.1, -.38))); hand(hL)
        hand(hR); tube([hR, hR+V((.02, -.03, .32))], .06, GLOVE); ball(.2, WHITE, hR+V((.02, -.03, .53)))
        tube([hR+V((.02-.34, -.03, .50)), hR+V((.02-.27, -.03, .66))], .016, FLAT); tube([hR+V((.02+.34, -.03, .56)), hR+V((.02+.27, -.03, .40))], .016, FLAT)
        leg(V((-.22, 0, .80)), V((-.42, -.05, .10)), V((-.06, -.1, 0)), -1); leg(V((.22, 0, .80)), V((.50, -.05, .10)), V((.16, -.1, .04)), 1)
    if num == 3:   # the little player: chubby, in the club's kit, the mark for a head
        k_ = .66; X3 = M.Translation((0, .0, 1.80)) @ M.Scale(k_, 4) @ M.Translation((0, 0, -LEG))
        before = set(bpy.data.objects); eye(P(1010, 512, -.10), .315, (.45, -.05), .02, -.10); eye(P(1345, 568, -.12), .345, (.45, -.05), .02, .10)
        grin(P(1262, 850, F), .25, .20); brow(P(880, 330, -.36), P(960, 255, -.40), P(1060, 300, -.36), .05); brow(P(1290, 350, -.36), P(1400, 285, -.40), P(1490, 370, -.36), .05)
        bpy.context.view_layer.update()
        for o in (set(bpy.data.objects)-before) | {o for o in keep if o.name.startswith('mark') and o is not TR}: o.matrix_world = X3 @ o.matrix_world
        c = V((.03, 0, 1.28)); R = .92; sc = (1, .84, .86)
        ball(R, FLAT, c, sc); zone(R, BLACK_ := mat('kit', '0A0A0A', .55, 0, .15), c, .58, 1, sc); zone(R, BLACK_, c, -1, -.38, sc); zone(R*1.004, GLOVE, c, .54, .60, sc)
        word('27', .62, GLOVE, c+V((0, -.79, .02)), .06); tube([c+V((0, 0, .7)), c+V((0, 0, .95))], .2, FLAT)
        for e, h, bend in ((-1, V((-1.22, -.45, 1.02)), V((-.28, -.1, .12))), (1, V((1.42, -.45, 1.22)), V((.1, -.1, -.24)))):
            sh_ = c+V((e*.74, 0, .30)); ball(.27, FLAT, sh_, (1, .95, .9)); arm(sh_, h, bend)
        hL, hR = V((-1.22, -.45, 1.02)), V((1.42, -.45, 1.22)); ball(.2, WHITE, hL+V((-.05, -.08, .78))); hand(hL); [ball(.066, GLOVE, hL+V((.16*cos(a), -.1, .12))) for a in (0, 1.6, 3.14)]
        u = V((.62, -.1, .9)); racket(hR, u, V((-.4, -1, .1))); hand(hR, u.normalized())
        for e in (-1, 1): tube([c+V((e*.36, 0, -.55)), c+V((e*.44, -.02, -.86))], .27, BLACK_); leg(c+V((e*.44, 0, -.80)), V((e*.50+.03, -.05, .10)), V((e*.03, -.05, 0)), e)
    # the number, on a small disc in front of the lens
    bpy.ops.mesh.primitive_cylinder_add(radius=.13, depth=.005, vertices=96); d = bpy.context.object; d.data.materials.append(mat('disc', 'FFFFFF', 1, .9, 0)); d.parent = CAM; d.location = (-.66, .66, -2.9)
    word(str(num), .19, mat('num', 'D41479', 1, .5, 0), (-.66, .66, -2.89), .001, CAM); CAM.data.dof.use_dof = False
    r.filepath = f'{OUT}/proto-{num}.png'; bpy.ops.render.render(write_still=True)
