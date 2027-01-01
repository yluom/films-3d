"""The reel's cover, last version: the mascot alone, and the ball with its print sharp and upright, the topspin told round it.
blender -b --factory-startup -P couverture-topspin.py -- OUT WIDTH SAMPLES mascot|balle|flou ; the other layers (arm, hall, blade.json) come from couverture.py."""
exec(open('couverture.py').read().split("if PART == 'main':")[0])
# the ball: bigger, lower right, its face turned to the eye; PX, PY, PR = centre and radius in the 1080 x 1920 picture
PX, PY, PR = 772, 992, 226
f_px = LENS/CAM.data.sensor_width*1080; D2 = RB*f_px/PR
ray = V(((PX-540)/f_px, (960-PY+UP*1080)/f_px, -1)); B0 = EYE+CQ @ (ray*D2) if (CQ := (pose(SE), CAM.matrix_world.to_quaternion())[1]) else None
toe = (EYE-B0).normalized(); up = CQ @ V((0, 1, 0)); ex = up.cross(toe).normalized(); ey = toe.cross(ex); FACE = M((ex, ey, toe)).transposed()
A = -1.0; d_ = ex*sin(A)+toe*cos(A); ax = ey.cross(d_).normalized()      # it flies to the left and at us: the top of the ball dives that way
def spun(a): BALL.matrix_world = M.Translation(B0) @ M.Rotation(a, 4, ax) @ FACE.to_4x4() @ M.Rotation(-pi/2, 4, 'X') @ M.Rotation(TH, 4, 'X')
TH = .0
def poly(name, v, f, m): me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o
S.view_settings.exposure = .32; pt = lambda an, rad, off: B0+(ey*sin(an)+d_*cos(an))*RB*rad+ax*RB*off
def veil(h):      # light without a surface: its strength is written on the points
    m = bpy.data.materials.new('filet'+h); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); N = lambda q: n.nodes.new('ShaderNode'+q); e_, tr_, mx, at_, o_ = N('Emission'), N('BsdfTransparent'), N('MixShader'), N('Attribute'), N('OutputMaterial')
    e_.inputs[0].default_value = rgb(h); at_.attribute_name = 'force'; L_ = n.links.new; L_(at_.outputs['Fac'], mx.inputs[0]); L_(tr_.outputs[0], mx.inputs[1]); L_(e_.outputs[0], mx.inputs[2]); L_(mx.outputs[0], o_.inputs[0]); m.surface_render_method = 'BLENDED'; return m
def filet(col, rad, off, a0, a1, wd, k):      # a thread of air round the spin axis: nothing at the tail, full near the front, pointed at both ends
    n = 120; v = []; f = []; w = []
    for i in range(n+1):
        u = i/n; an = a0+(a1-a0)*u; w_ = wd*u**1.1*(1-u)**.45*1.75; v += [pt(an, rad-w_, off), pt(an, rad+w_, off)]; w += [k*min(1, u*1.5)**1.4]*2
        if i: f.append((2*i-2, 2*i-1, 2*i+1, 2*i))
    o = poly('filet', v, f, veil(col)); o.visible_shadow = False; at = o.data.attributes.new('force', 'FLOAT', 'POINT'); at.data.foreach_set('value', w); return o
if PART == 'mascot':
    only((set(bpy.data.objects)-keep2-{o for o in bpy.data.objects if o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name.split('.')[0] in ('streak', 'ring', 'ray0')}) | set(MARK)); still(f'{OUT}/mascot.png')
elif PART == 'flou':
    only(set(BALLS)); ps = []; n = 40; S.eevee.taa_render_samples = 12
    for i in range(n): spun(-1.3*i/(n-1)); ps.append(f'{OUT}/_b{i}.png'); still(ps[-1])
    stack(ps, [1/n]*n, f'{OUT}/balle-flou.png'); json.dump([PX, PY, PR], open(f'{OUT}/balle.json', 'w'))
else:
    spun(0); new = set()
    path = lambda u: bez((B0-d_*RB*.1, B0-d_*RB*1.5+ey*RB*1.5-toe*RB*2, B0-d_*RB*1.5+ey*RB*3.6-toe*RB*5, B0+d_*RB*.6+ey*RB*3.9-toe*RB*7), u)
    old = set(bpy.data.objects); tube([path(i/60) for i in range(61)], RB*.66, mat('tr', 'FF2E96', .5, 1.5), lambda u: max((1-u)**1.15, .01))
    for q in (('FFFFFF', 1.10, 0, 2.85, .16, .050, .95), ('FF4FA3', 1.21, .03, 2.65, .36, .040, .90), ('FFFFFF', 1.30, .0, 2.45, .66, .018, .75), ('FFFFFF', 1.10, 0, 5.9, 3.7, .028, .65), ('FF4FA3', 1.19, 0, 5.5, 4.0, .014, .5)): filet(*q)
    only((set(bpy.data.objects)-old) | set(BALLS)); still(f'{OUT}/balle-filets.png')
