# The club lettering cut out of its black sheet: assets/cartoon/dos.png, in white.
import bpy,numpy as np
i=bpy.data.images.load('//' if 0 else __import__('os').path.abspath('assets/club/lettrage-maillot.png'));w,h=i.size;a=np.array(i.pixels[:]).reshape(h,w,4);l=np.clip((a[...,:3].max(-1)-.25)*3,0,1);l[:int(h*.35)]=0;l[int(h*.70):]=0
ys,xs=np.where(l>.5);y0,y1,x0,x1=ys.min()-4,ys.max()+5,xs.min()-4,xs.max()+5;o=np.ones((y1-y0,x1-x0,4),np.float32);o[...,3]=l[y0:y1,x0:x1];print('SIZE',o.shape)
j=bpy.data.images.new('d',o.shape[1],o.shape[0],alpha=True);j.pixels=o.ravel().tolist();j.filepath_raw='assets/cartoon/dos.png';j.file_format='PNG';j.save()
