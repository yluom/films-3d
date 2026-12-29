# Quick look in Blender: blender -b -P vue.py -- out.png mode
import bpy,sys,os,math,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from mathutils import Matrix,Vector
def clear():bpy.ops.wm.read_factory_settings(use_empty=True)
MAT={}
def mat(rough=.5,img=None,sss=.0,name=None):
    k=(rough,img,sss)
    if k in MAT:return MAT[k]
    m=bpy.data.materials.new('m');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough
    a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='c'
    if img:
        i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(img);t.links.new(i.outputs[0],b.inputs['Base Color']);t.links.new(i.outputs[1],b.inputs['Alpha']);m.surface_render_method='DITHERED'
    else:t.links.new(a.outputs[0],b.inputs['Base Color'])
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Scale'].default_value=.02
    MAT[k]=m
    if BD:toonize(m)
    return m
# film axes (x forward, y up, z right) to Blender (z up)
AX=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
import os as _o
BD=_o.environ.get('BD')
def toonize(m):
    t=m.node_tree;b=t.nodes['Principled BSDF'];src=b.inputs['Base Color'].links[0].from_socket;d=t.nodes.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(1,1,1,1);r=t.nodes.new('ShaderNodeShaderToRGB');t.links.new(d.outputs[0],r.inputs[0])
    w=t.nodes.new('ShaderNodeRGBToBW');t.links.new(r.outputs[0],w.inputs[0]);k=t.nodes.new('ShaderNodeValToRGB');k.color_ramp.interpolation='CONSTANT';e=k.color_ramp.elements;e[0].color=(.30,.22,.46,1);e[1].position=.24;e[1].color=(.98,.97,.95,1);x=e.new(.95);x.color=(1.35,1.3,1.25,1);t.links.new(w.outputs[0],k.inputs[0])
    mm=t.nodes.new('ShaderNodeMixRGB');mm.blend_type='MULTIPLY';mm.inputs[0].default_value=1;t.links.new(src,mm.inputs[1]);t.links.new(k.outputs[0],mm.inputs[2]);em=t.nodes.new('ShaderNodeEmission');t.links.new(mm.outputs[0],em.inputs[0]);o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]
    al=b.inputs['Alpha'].links
    if al:
        tr=t.nodes.new('ShaderNodeBsdfTransparent');mi=t.nodes.new('ShaderNodeMixShader');t.links.new(al[0].from_socket,mi.inputs[0]);t.links.new(tr.outputs[0],mi.inputs[1]);t.links.new(em.outputs[0],mi.inputs[2]);t.links.new(mi.outputs[0],o.inputs[0])
    else:t.links.new(em.outputs[0],o.inputs[0])
INK=[]
def hull(o,m,M,w=.0024):
    import copy;h=copy.copy(m);h.v=m.v+m.n*w;h.q=m.q[:,::-1];h.n=-m.n;me=o.data.copy();me.vertices.foreach_set('co',h.v.ravel());me.flip_normals();me.materials.clear()
    if not INK:
        k=bpy.data.materials.new('ink');k.use_nodes=True;t=k.node_tree;e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(.012,.006,.02,1);t.links.new(e.outputs[0],[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]);k.use_backface_culling=True;INK.append(k)
    me.materials.append(INK[0]);q=bpy.data.objects.new('h',me);bpy.context.scene.collection.objects.link(q);q.matrix_world=o.matrix_world
def add(m,M=None,rough=.5,img=None,sss=0.):
    me=bpy.data.meshes.new('x');me.from_pydata([],[],[]);nv=len(m.v);me.vertices.add(nv);me.vertices.foreach_set('co',m.v.ravel());nq=len(m.q);me.loops.add(4*nq);me.loops.foreach_set('vertex_index',m.q.astype(np.int32).ravel());me.polygons.add(nq);me.polygons.foreach_set('loop_start',np.arange(0,4*nq,4,dtype=np.int32));me.update(calc_edges=True)
    a=me.color_attributes.new('c','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([m.c,np.ones((nv,1),np.float32)],1).astype(np.float32).ravel())
    u=me.uv_layers.new(name='u');u.data.foreach_set('uv',m.uv[m.q.ravel()].astype(np.float32).ravel())
    me.normals_split_custom_set_from_vertices(m.n.astype(float).tolist())
    o=bpy.data.objects.new('x',me);o.data.materials.append(mat(rough,img,sss));bpy.context.scene.collection.objects.link(o);o.matrix_world=AX@(M or Matrix())
    if BD and not img and len(m.v)>600:hull(o,m,M)
    return o
def light(p,aim,e,s,c):
    d=bpy.data.lights.new('l','AREA');d.energy=e;d.size=s;d.color=c;o=bpy.data.objects.new('l',d);bpy.context.scene.collection.objects.link(o);p=AX@Vector(p);aim=AX@Vector(aim);o.location=p;o.rotation_euler=(aim-p).to_track_quat('-Z','Y').to_euler()
def shoot(path,eye,aim,mm,w=540,h=960):
    s=bpy.context.scene;c=bpy.data.cameras.new('c');c.lens=mm;c.sensor_fit='VERTICAL';c.sensor_height=36;o=bpy.data.objects.new('c',c);s.collection.objects.link(o);p=AX@Vector(eye);a=AX@Vector(aim);o.location=p;o.rotation_euler=(a-p).to_track_quat('-Z','Y').to_euler();s.camera=o
    s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=24;s.render.resolution_x=w;s.render.resolution_y=h;s.view_settings.view_transform='Standard' if BD else 'AgX';s.view_settings.look='None' if BD else 'AgX - Medium High Contrast';s.render.filepath=path;bpy.ops.render.render(write_still=True)
def studio(aim):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.055,.04,.09,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.6
    ax,ay,az=aim;light((ax+1.6,ay+1.0,az-1.1),aim,48,.9,(1,.93,.86));light((ax+1.4,ay+.1,az+1.5),aim,14,1.4,(.65,.75,1));light((ax-1.2,ay+.8,az+1.0),aim,60,.7,(1,.1,.6));light((ax-1.3,ay+.6,az-1.0),aim,40,.7,(.3,.6,1))
