import sys,struct,json;sys.path.insert(0,'/home/user/roti');import kue as K;from kue import *
bpy.ops.wm.read_factory_settings(use_empty=True);O='/home/user/roti/web/data/';X0=-.4
def tulis(nama,P,F,**at):
    lo,hi=P.min(0),P.max(0);q=np.round((P-lo)/(hi-lo)*65535).astype('<u2');B=[('p',q)]+list(at.items())+[('i',F.astype('<u4' if len(P)>65535 else '<u2'))];h=[];o=0;D=b''
    for k,a in B:
        while len(D)%4:D+=b'\0'
        h.append([k,a.dtype.str[1:],len(D),int(a.size)]);D+=a.tobytes()
    j=json.dumps(dict(lo=lo.tolist(),hi=hi.tolist(),b=h)).encode();j+=b' '*(-len(j)%4);open(O+nama,'wb').write(struct.pack('<I',len(j))+j+D);print(nama,len(P),len(F),len(D)//1024,'KB')
def scan(sisi):
    bpy.ops.import_scene.gltf(filepath=B+'m/croissant/croissant.gltf');o=[x for x in bpy.context.selected_objects if x.type=='MESH'][0];bpy.context.view_layer.objects.active=o;o.scale=(100,)*3;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    w=o.modifiers.new('w','WELD');w.merge_threshold=.002;s=o.modifiers.new('s','SUBSURF');s.levels=2
    for q in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=q.name)
    if sisi:
        bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.bisect(plane_co=(X0,0,0),plane_no=(1,0,0),clear_inner=sisi>0,clear_outer=sisi<0);bpy.ops.object.mode_set(mode='OBJECT')
    return o
for sisi,n in((1,'kanan.bin'),(-1,'kiri.bin')):
    o=scan(sisi);m=o.data;m.calc_loop_triangles();uv=m.uv_layers[0].data;V=np.array([v.co[:] for v in m.vertices]);N=np.array([v.normal[:] for v in m.vertices]);T=np.array([t.loops[:] for t in m.loop_triangles]);lv=np.array([l.vertex_index for l in m.loops]);U=np.array([u.uv[:] for u in uv])
    k=np.concatenate([lv[:,None],np.round(U*65535)],1).astype(int);u,ix,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
    # normal dari permukaan utuh supaya sambungannya tak terlihat saat menyatu
    tulis(n,V[u[:,0]],inv[T].reshape(-1),t=np.clip(u[:,1:],0,65535).astype('<u2'),n=np.round(N[u[:,0]]*127).astype('i1'))
    bpy.data.objects.remove(o)
o,g,c=belah(1,X0);m=g.data;P=np.array([v.co[:] for v in m.vertices]).reshape(1100,520,3);C=np.empty(1100*520*4,'f');m.color_attributes['w'].data.foreach_get('color',C);C=C.reshape(1100,520,4)[...,:3]
nz=min(v.co.z for v in o.data.vertices)+o.location.z
ia=np.arange(0,1100,3);ib=np.unique(np.r_[np.round(np.linspace(0,1,150)**.8*495).astype(int),np.arange(496,520,4),519]);Q=P[ia][:,ib];Cc=C[ia][:,ib];Cc=np.where(Cc<=.0031308,Cc*12.92,1.055*np.maximum(Cc,0)**(1/2.4)-.055)
# bayangan rongga: makin dalam makin gelap
dep=np.clip((Q[...,0]-X0)/1.15,0,1);Cc=Cc*(1-.55*dep**1.3)[...,None]
Q=Q.copy();Q[...,2]-=0
a,b=len(ia),len(ib);I=np.arange(a*b).reshape(a,b);I=np.vstack([I,I[:1]]);F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1)
a1,b1=Q.reshape(-1,3)[F[0::3]],Q.reshape(-1,3)[F[1::3]];c1=Q.reshape(-1,3)[F[2::3]];s=np.cross(b1-a1,c1-a1)[:,0].sum()
if s>0:F=F.reshape(-1,3)[:,::-1].reshape(-1)
tulis('dalam.bin',Q.reshape(-1,3),F,c=np.clip(np.round(Cc*255),0,255).astype('u1').reshape(-1,3));print('dasar croissant scan vs belah z',nz)
im=K._I;T='/home/user/roti/bahan/m/croissant/textures/croissant_';d=im.open(T+'diff_4k.jpg').convert('RGB');n=im.open(T+'nor_gl_4k.jpg').convert('RGB')
for s,t in((2048,''),(1024,'_k')):d.resize((s,s),im.LANCZOS).save(f'/home/user/roti/web/img/kulit{t}.webp',quality=84,method=6);n.resize((s,s),im.LANCZOS).save(f'/home/user/roti/web/img/kulit_n{t}.webp',quality=86,method=6)
