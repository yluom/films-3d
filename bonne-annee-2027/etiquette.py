"""The print of the ball, 2048 x 2048 on transparent: the official mark, the club's name, the wish. blender -b --factory-startup -P etiquette.py -- x 64 1 1"""
exec(open('protos.py').read().split("for num in [int(p)")[0])
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def flat(n, h=None, img=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out, e = t.nodes.new('ShaderNodeOutputMaterial'), t.nodes.new('ShaderNodeEmission')
    if h: e.inputs[0].default_value = rgb(h); t.links.new(e.outputs[0], out.inputs[0]); return m
    i, tr_, mx = t.nodes.new('ShaderNodeTexImage'), t.nodes.new('ShaderNodeBsdfTransparent'), t.nodes.new('ShaderNodeMixShader'); i.image = img
    t.links.new(i.outputs[0], e.inputs[0]); t.links.new(i.outputs[1], mx.inputs[0]); t.links.new(tr_.outputs[0], mx.inputs[1]); t.links.new(e.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], out.inputs[0]); m.surface_render_method = 'DITHERED'; return m
W_ = .98; bpy.ops.mesh.primitive_plane_add(size=1, location=(.05, .345, 0)); o = bpy.context.object; o.scale = (W_, W_*TH/TW, 1); o.data.materials.append(flat('mk', img=ONWHITE))
def put(s_, font, wide, y, h):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s_; c.font = bpy.data.fonts.load(os.path.abspath(font)); c.size = 1; o = obj('t', c, flat(s_, h)); bpy.context.view_layer.update()
    x = [v[0] for v in o.bound_box]; z = [v[1] for v in o.bound_box]; k = wide/(max(x)-min(x)); o.scale = (k, k, 1); o.location = (-k*(max(x)+min(x))/2, y-k*(max(z)+min(z))/2, .01)
put('TT SAINT JORY', 'Montserrat-ExtraBold.ttf', .70, -.105, '0A0A0A'); put('BONNE ANNÉE', 'Montserrat-ExtraBoldItalic.ttf', 1.34, -.290, '0A0A0A'); put('2027', 'Montserrat-ExtraBoldItalic.ttf', .86, -.560, 'D41479')
CAM = obj('c', bpy.data.cameras.new('c')); S.camera = CAM; CAM.data.type = 'ORTHO'; CAM.data.ortho_scale = 2; CAM.location = (0, 0, 5)
w.node_tree.nodes['Background'].inputs[1].default_value = 0; r.film_transparent = True; r.resolution_x = r.resolution_y = 2048; S.view_settings.exposure = 0; S.eevee.taa_render_samples = 32; r.image_settings.color_mode = 'RGBA'; r.filepath = os.path.abspath('etiquette.png'); bpy.ops.render.render(write_still=True)
