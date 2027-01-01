"""The cover seen from below (B3), in layers, all with the same camera: the sharp mascot and ball, the smear of the arm, the smear of the turning ball, the hall alone.
blender -b --factory-startup -P couverture.py -- OUT WIDTH SAMPLES main|arm|ball|hall ; the path of the blade goes to OUT/blade.json."""
import sys, json
PART = sys.argv[-1]; sys.argv[-1] = '0'
exec(open('base.py').read().split("def shot(path):")[0].replace("'E22289', .5, 1.6", "'F0309A', .5, .9").replace("((0, .13, .20), (.17, .085, .07), (-.17, .10, .07))", "((0, .080, .15),)"))
from bpy_extras.object_utils import world_to_camera_view as wcv
S.eevee.shadow_ray_count = 4; us = star = lambda *a: None; B2 = -9; ROLL = -.13
EYE, LOOK, LENS, UP = V((-.5, -4.6, 1.25)), V((.25, 1.1, 2.15)), 33.5, -.062; f_ = (LOOK-EYE).normalized(); CAM.data.shift_y = UP; camera = lambda t: (EYE, f_, LENS, ROLL)
q_ = f_.to_track_quat('-Z', 'Y'); D_ = 1.65; unit = D_*CAM.data.sensor_width/LENS/1920; N_ = EYE+q_ @ V(((.755-.5)*1080*unit, (.5-.53)*1920*unit+UP*1920*unit, -D_))
SE = HIT2+.085; flight = lambda s: bez((C2, C2+V((.1, -1.2, 1.3)), N_+V((.5, 2.2, 1.0)), N_), clamp((s-HIT2)/(SE-HIT2)))
limb_, marks = limb, []; OFF = {o for o in bpy.data.objects if o.hide_render}
def limb(*a): marks.append(set(bpy.data.objects)); return limb_(*a)
def pose(s):
    marks.clear(); frame(s+HOLD if s > HIT2 else s); CAM.data.dof.use_dof = False; return marks[1]-marks[0]      # what the right arm is made of
def only(keep):
    for o in bpy.data.objects:
        if o.type not in ('LIGHT', 'CAMERA'): o.hide_render = o not in keep or o in OFF
AX = M.Rotation(ROLL, 3, 'Y') @ V((.86, -.36, .36)).normalized()
def spun(a): BALL.matrix_world = M.Translation(N_) @ CAM.matrix_world.to_3x3().to_4x4() @ M.Rotation(.35, 4, 'Z') @ M.Rotation(-pi/2, 4, 'X') @ M.Rotation(.42+a, 4, 'X')
BALLS = [BALL]+[o for o in bpy.data.objects if o.parent is BALL]
def still(path): r.filepath = path; bpy.ops.render.render(write_still=True)
def stack(paths, weights, out):
    acc = 0
    for p, w_ in zip(paths, weights): i = bpy.data.images.load(p); a = np.empty(i.size[0]*i.size[1]*4, np.float32); i.pixels.foreach_get(a); a = a.reshape(-1, 4).copy(); a[:, :3] = a[:, :3]*a[:, 3:]; acc = acc+a*w_; size = tuple(i.size); bpy.data.images.remove(i); os.remove(p)
    acc[:, :3] /= np.maximum(acc[:, 3:], 1e-5); acc[:, 3] = np.clip(acc[:, 3], 0, 1); o = bpy.data.images.new('o', *size, alpha=True); o.pixels.foreach_set(acc.astype(np.float32).ravel()); o.filepath_raw = out; o.file_format = 'PNG'; o.save()
r.resolution_y = W*16//9//2*2; r.film_transparent = True; r.image_settings.color_mode = 'RGBA'; S.eevee.taa_render_samples = SPP; S.view_settings.exposure = .1
if PART == 'main':
    pose(SE); fresh = set(bpy.data.objects)-keep2; spun(0); S.view_settings.exposure = .32
    for ph, m in ((0, 'w'), (pi, 'w')):      # the trail is wound by the spin
        pts = []
        for i in range(90):
            s = SE-.004-(SE-HIT2)*.72*i/89; p = flight(s); d = (flight(s+.002)-p).normalized() if s+.002 < SE else (p-flight(s-.002)).normalized(); x = d.cross(V((0, 0, 1))).normalized(); y = x.cross(d); an = ph+.16*i; pts.append(p+(x*cos(an)+y*sin(an))*(.215*(1-i/89)**.8+.02))
        tube(pts, .011, mat('wind', 'FFFFFF', .5, 1.4), lambda u: max((1-u)**.9, .02))
    only((set(bpy.data.objects)-keep2) | set(MARK) | set(BALLS)); still(f'{OUT}/main.png')
elif PART == 'arm':
    n = 44; path = []; ps = []; r.resolution_percentage = 50; S.eevee.taa_render_samples = 8
    for i in range(n):
        s = HIT2-.055+(SE-HIT2+.045)*i/(n-1); arm_ = pose(s); rk_ = [o for o in arm_ if o.name.startswith('rk')]; mw = rk_[0].matrix_world
        bpy.context.view_layer.update(); path.append([[round(c, 4) for c in wcv(S, CAM, mw @ V((0, y, 0)))[:2]] for y in (1.12, .68, .24)])
        only(arm_); ps.append(f'{OUT}/_a{i}.png'); still(ps[-1])
    path.append([round(c, 4) for c in wcv(S, CAM, N_)[:2]]+[round(wcv(S, CAM, N_+q_ @ V((RB, 0, 0)))[0]-wcv(S, CAM, N_)[0], 4)]); json.dump(path, open(f'{OUT}/blade.json', 'w')); w_ = [(i+3)**1.1 for i in range(n)]; stack(ps, [x/sum(w_)*3.4 for x in w_], f'{OUT}/arm.png')
elif PART == 'ball':
    pose(SE); ps = []; S.eevee.taa_render_samples = 12; S.view_settings.exposure = .32; only(set(BALLS)); n = 26
    for i in range(n): spun(-1.15*i/(n-1)); ps.append(f'{OUT}/_b{i}.png'); still(ps[-1])
    stack(ps, [1/n]*n, f'{OUT}/ball.png')
else:
    pose(SE); only(keep2-set(MARK)-set(BALLS)); r.film_transparent = False; S.view_settings.exposure = .55; still(f'{OUT}/hall.png')
