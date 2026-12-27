import sys,os,json,random;sys.path.insert(0,'/home/user/roti');import bpy,math,numpy as np
from mathutils import Vector
B='/home/user/roti/bahan/';r=random.Random(5)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;COL=S.collection
def lin(h):h=h.lstrip('#');return tuple((lambda c:c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(0,2,4))
def mat(n,c='#888888',k=.5,m=0,coat=0,em=0,tex=None,sk=1,bump=0,tint=None):
    if n in bpy.data.materials:return bpy.data.materials[n]
    M=bpy.data.materials.new(n);M.use_nodes=True;t=M.node_tree;N=t.nodes;L=t.links.new;b=N['Principled BSDF'];I=b.inputs;I['Base Color'].default_value=(*lin(c),1);I['Roughness'].default_value=k;I['Metallic'].default_value=m;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.12
    if em:I['Emission Color'].default_value=(*lin(c),1);I['Emission Strength'].default_value=em
    if tex:
        tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(sk,)*3;L(tc.outputs['Object'],mp.inputs[0])
        def im(s,cs):
            i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(B+f't/{tex}_{s}.jpg',check_existing=True);i.image.colorspace_settings.name=cs;i.projection='BOX';i.projection_blend=.15;L(mp.outputs[0],i.inputs[0]);return i.outputs[0]
        d=im('d','sRGB')
        if tint:x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(*lin(tint),1);L(d,x.inputs[6]);d=x.outputs[2]
        L(d,I['Base Color'])
        if os.path.exists(B+f't/{tex}_r.jpg'):L(im('r','Non-Color'),I['Roughness'])
        if bump:u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.01;L(im('h' if os.path.exists(B+f't/{tex}_h.jpg') else 'd','Non-Color'),u.inputs['Height']);L(u.outputs[0],I['Normal'])
    return M
def kaca():
    if 'kaca' in bpy.data.materials:return bpy.data.materials['kaca']
    M=bpy.data.materials.new('kaca');M.use_nodes=True;t=M.node_tree;N=t.nodes;L=t.links.new;N.remove(N['Principled BSDF']);a=N.new('ShaderNodeBsdfTransparent');g=N.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.01;f=N.new('ShaderNodeFresnel');f.inputs[0].default_value=1.35;x=N.new('ShaderNodeMixShader');ge=N.new('ShaderNodeNewGeometry');mt=N.new('ShaderNodeMath');mt.operation='MULTIPLY_ADD';mt.inputs[1].default_value=-1;mt.inputs[2].default_value=1;L(ge.outputs['Backfacing'],mt.inputs[0]);mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L(f.outputs[0],mu.inputs[0]);L(mt.outputs[0],mu.inputs[1]);mi=N.new('ShaderNodeMath');mi.operation='MINIMUM';mi.inputs[1].default_value=.45;L(mu.outputs[0],mi.inputs[0]);L(mi.outputs[0],x.inputs[0]);L(a.outputs[0],x.inputs[1]);L(g.outputs[0],x.inputs[2]);L(x.outputs[0],N['Material Output'].inputs[0]);return M
def kotak(x,y,z,w,d,h,m,bev=.008,nama='k'):
    """Balok: pusat x,y; alas z."""
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2));o=bpy.context.object;o.scale=(w,d,h);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);o.name=nama
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=min(bev,w*.4,d*.4,h*.4);b.segments=3;b.harden_normals=True
        for p in o.data.polygons:p.use_smooth=True
    return o
def panel(x,z,w,h,m,y=0):
    """Panel kayu berbingkai seperti toko tua."""
    kotak(x,y-.012,z,w,.024,h,m,.004);t=.045
    for a in(z+.03,z+h-.03-t):kotak(x,y-.035,a,w-.06,.03,t,m,.012)
    for a in(x-w/2+.03+t/2,x+w/2-.03-t/2):kotak(a,y-.035,z+.03,t,.03,h-.06,m,.012)
def teks(s,x,y,z,uk,m,f='bagelfatone_BagelFatOne-Regular.ttf',tebal=.018,rot=(math.pi/2,0,0),al='CENTER'):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.font=bpy.data.fonts.load(B+'f/'+f,check_existing=True);c.size=uk;c.extrude=tebal;c.bevel_depth=.004 if tebal>.004 else 0;c.align_x=al;c.align_y='CENTER';o=bpy.data.objects.new('t',c);o.location=(x,y,z);o.rotation_euler=rot;COL.objects.link(o);c.materials.append(m);return o
def model(n,pos,rz=0,sk=1,pilih=None):
    q=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=B+f'm/{n}/{n}.gltf');new=[o for o in bpy.data.objects if o not in q]
    e=bpy.data.objects.new(n,None);COL.objects.link(e)
    for o in new:
        if pilih and o.type=='MESH' and pilih not in o.name:bpy.data.objects.remove(o);continue
        if o.parent is None:
            o.parent=e
            if pilih:o.location=(0,0,0)
    e.location=pos;e.rotation_euler=(0,0,rz);e.scale=(sk,)*3;return e
KUE={}
def kue(n):
    if not os.path.exists(B+f'kue/{n}.blend'):n='croissant'
    if n not in KUE:
        with bpy.data.libraries.load(B+f'kue/{n}.blend') as(a,b):b.objects=[x for x in a.objects if x==n][:1]
        o=b.objects[0];KUE[n]=(o.data,o.bound_box[0][2] if 0 else min(v[2] for v in o.bound_box))
    return KUE[n]
def sajikan(n,x,y,z,rz=0,sk=1.,rx=0):
    d,z0=kue(n);o=bpy.data.objects.new(n,d);k=.01*sk;o.scale=(k,)*3;o.location=(x,y,z-z0*k);o.rotation_euler=(rx,0,rz);COL.objects.link(o);return o
def lampu(p,ke,w,sz,c,t='AREA'):
    l=bpy.data.lights.new('l',t);l.energy=w;l.color=c
    if t=='AREA':l.shape='RECTANGLE';l.size,l.size_y=sz
    else:l.shadow_soft_size=sz
    o=bpy.data.objects.new('l',l);o.location=p;o.rotation_euler=(Vector(ke)-Vector(p)).to_track_quat('-Z','Y').to_euler();COL.objects.link(o);return o
kayu=mat('kayu','#570c1e',.32,coat=.6);kayu2=mat('kayu2','#43081a',.35,coat=.5);emas=mat('emas','#d9a441',.24,1);tulis=mat('tulis','#f2b63c',.35,.35,em=.35);batu=mat('batu','#d9c39c',.8);hitam=mat('besi','#15161a',.4,.8);putih=mat('putih','#f3ead8',.5);marmer=mat('marmer',tex='marble_01',sk=1.1,coat=.4);oak=mat('oak',tex='oak_veneer_01',sk=.9,tint='#e0b482');parket=mat('parket',tex='herringbone_parquet',sk=.55,bump=.3);ubin=mat('ubin',tex='long_white_tiles',sk=.8,bump=.5);jalan=mat('jalan',tex='cobblestone_floor_08',sk=.42,bump=1.2,tint='#cfc4b8');krem=mat('krem','#ffdf8a',.75);bord=mat('bord','#7a1230',.75);hangat=mat('hangat','#ffd9a0',.5,em=14);bohlam=mat('bohlam','#ffc476',.5,em=60);kertas=mat('kertas','#fff6e0',.7);papan=mat('papan','#1d2321',.85);kuning=mat('kuning','#ffd35c',.5)
# ---------- jalan dan fasad
kotak(0,-8,-.2,40,16,.2,jalan,0);kotak(0,-.7,0,40,1.45,.035,mat('trotoar','#b9ad9b',.85),.01)
W=3.55;H=3.35
def lubang(x0,x1,z0,z1,m,y0=0,y1=.35):kotak((x0+x1)/2,(y0+y1)/2,z0,x1-x0,y1-y0,z1-z0,m,0)
# batu di atas toko, dengan dua jendela tinggi
for x0,x1 in((-14,-W),(W,14)):lubang(x0,x1,0,9,batu)
zs=[H+.55,H+1.0,H+3.3,9];lubang(-W,W,H,zs[1],batu)
for x0,x1 in((-W,-2.45),(-1.35,1.35),(2.45,W)):lubang(x0,x1,zs[1],zs[2],batu)
lubang(-W,W,zs[2],9,batu)
alur=mat('alur','#bfae91',.9)
for z in np.arange(.45,9,.45):
    for x0,x1 in((-14,-W-.02),(W+.02,14)) if z<H+1 or 1 else ():kotak((x0+x1)/2,-.001,z,x1-x0,.006,.014,alur,0)
    if z>H+.6 and not(zs[1]<z<zs[2]):kotak(0,-.001,z,2*W,.006,.014,alur,0)
kotak(0,-.12,H+.50,2*W+1.2,.36,.12,batu,.03);kotak(0,-.08,H+.40,2*W+.9,.24,.10,batu,.02)
for x in(-1.9,1.9):
    kotak(x,.12,zs[1],1.1,.05,2.3,mat('gelap','#1b1f2b',.2),0);kotak(x,.05,zs[1]-.05,1.2,.18,.07,batu,.01);kotak(x,-.05,zs[2],1.34,.2,.16,batu,.03)
    for a in(-.55,0,.55):kotak(x+a,.05,zs[1],.07,.08,2.3,putih,.01)
    for z in(0,.75,1.5,2.24):kotak(x,.05,zs[1]+z,1.1,.08,.06,putih,.01)
    kotak(x,-.24,zs[1]+.72,1.3,.03,.03,hitam,.004);kotak(x,-.24,zs[1]+.05,1.3,.03,.025,hitam,.004)
    for i in range(14):kotak(x-.62+i*1.24/13,-.24,zs[1]+.05,.014,.014,.68,hitam,0)
# toko kayu
for x in(-W+.13,W-.13,-.86,.86):
    kotak(x,-.05,0,.26 if abs(x)>1 else .2,.16,2.62,kayu,.01);panel(x,.62,.2 if abs(x)>1 else .15,1.85,kayu,-.13);kotak(x,-.08,0,.31 if abs(x)>1 else .25,.2,.16,kayu2,.012);kotak(x,-.08,2.55,.31 if abs(x)>1 else .25,.2,.1,kayu,.02)
kotak(0,-.05,2.62,2*W,.2,.66,kayu,.01);kotak(0,-.14,3.24,2*W+.16,.36,.1,kayu,.03);kotak(0,-.10,3.17,2*W+.08,.26,.07,kayu2,.02);kotak(0,-.12,2.62,2*W+.04,.22,.05,kayu2,.015)
teks('Renyah',0,-.168,2.965,.5,tulis)
for s in(-1,1):teks('boulangerie' if s<0 else 'pâtisserie',s*2.35,-.16,2.90,.27,tulis,tebal=.01)
for s in(-1,1):
    cx=s*2.13;w=2.34
    kotak(cx,-.02,0,w,.12,.58,kayu,.01)
    for a in(-.77,0,.77):panel(cx+a,.08,.72,.44,kayu,-.08)
    kotak(cx,-.05,.56,w,.24,.06,kayu2,.015);kotak(cx,.0,2.5,w,.1,.12,kayu,.01)
    k=kotak(cx,.0,.62,w,.012,1.9,kaca(),0);kotak(cx,.0,.62,.05,.07,1.9,kayu,.01)
    # etalase jendela: dua undakan marmer
    kotak(cx,.42,.60,w,.62,.04,marmer,.01);kotak(cx,.56,.86,w-.2,.32,.03,marmer,.008)
    for a in(-.9,0,.9):kotak(cx+a,.56,.64,.05,.2,.22,emas,.005)
    J=['croissant','cromboloni','kubus','crookie','fraise','dubai','painchoco','canele'];J=J if s<0 else J[::-1]
    kotak(cx,.60,1.16,w-.3,.26,.025,marmer,.008)
    for a in(-.9,0,.9):kotak(cx+a,.62,.89,.04,.14,.27,emas,.005)
    for i in range(6):sajikan(J[(i*5+1)%8],cx-.8+i*.32,.60,1.186,r.uniform(1,1.5),1.45)
    for i in range(8):
        x=cx-.98+i*.28;n=J[i]
        for b in range(1):sajikan(n,x+r.uniform(-.01,.01),.27+b*.15,.642,(1.2 if n in('croissant','crookie','fraise','dubai','painchoco') else r.random()*6)+r.uniform(-.1,.1),1.4)
    for i in range(7):sajikan(J[(i*3+2)%8],cx-.84+i*.28,.50,.892,r.uniform(1,1.5),1.4)
    lampu((cx,.25,2.42),(cx,.42,.8),46,(2.1,.2),(1,.84,.62));kotak(cx,.35,2.44,2.1,.1,.03,hangat,0)
    # bingkai kue kecil gantung harga
    # tenda bergaris
    n=14
    for i in range(n):
        x0=cx-1.24+i*2.48/n;x1=x0+2.48/n;m=krem if i%2 else bord;V=[];F=[];Q=8
        for j in range(Q+1):t=j/Q;V+=[(x0,-.16-1.05*t,2.60-.42*t-.06*math.sin(t*math.pi)),(x1,-.16-1.05*t,2.60-.42*t-.06*math.sin(t*math.pi))]
        for j in range(Q):F.append((2*j,2*j+1,2*j+3,2*j+2))
        b0=len(V);K=12
        for j in range(K+1):a=j/K;V+=[(x0+(x1-x0)*a,-1.21,2.18),(x0+(x1-x0)*a,-1.215,2.10-.075*math.sin(a*math.pi))]
        for j in range(K):F.append((b0+2*j,b0+2*j+1,b0+2*j+3,b0+2*j+2))
        me=bpy.data.meshes.new('tenda');me.from_pydata(V,[],F);me.materials.append(m);o=bpy.data.objects.new('tenda',me);COL.objects.link(o);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.006
        for p in me.polygons:p.use_smooth=True
# pintu terbuka ke dalam
for s in(-1,1):
    e=bpy.data.objects.new('pintu',None);COL.objects.link(e);ob=set(bpy.data.objects)
    kotak(-s*.33,0,0,.66,.045,.72,kayu,.006);panel(-s*.33,.1,.5,.52,kayu,-.022);kotak(-s*.33,0,.72,.56,.01,1.66,kaca(),0)
    for a in(-s*.045,-s*.615):kotak(a,0,.72,.09,.045,1.66,kayu,.006)
    kotak(-s*.33,0,2.34,.66,.045,.16,kayu,.006);kotak(-s*.6,-.05,.95,.022,.03,.42,emas,.008)
    for o in set(bpy.data.objects)-ob:o.parent=e
    e.location=(s*.75,.06,.02);e.rotation_euler.z=-s*1.32
kotak(0,-.02,0,1.52,.4,.03,marmer,.008)
# perabot jalan
model('outdoor_table_chair_set_01',(-2.75,-1.75,.035),.5);PT=model('standing_chalkboard_01',(2.35,-1.45,.035),-.42,.86);model('street_lamp_01',(5.2,-1.2,.035),0)
for x,y,n,k,rz in((-1.02,-.42,'potted_plant_01',.92,.5),(1.02,-.42,'potted_plant_01',.92,2.6),(3.45,-.5,'potted_plant_02',1.15,1),(-3.6,-.45,'potted_plant_01',1.1,4),(4.1,-.45,'potted_plant_01',1.15,5.1)):model(n,(x,y,.035),rz,k)
# ---------- dalam toko
D=4.7
kotak(0,D/2+.1,-.02,2*W,D,.03,parket,0);kotak(0,D+.15,0,2*W,.1,3.3,ubin,0)
dindin=mat('dinding','#f6e3b4',.85)
for s in(-1,1):kotak(s*(W+.0),D/2+.2,0,.1,D,3.3,dindin,0)
kotak(0,D/2+.1,3.15,2*W,D,.1,mat('plafon','#f8edd4',.9),0);kotak(0,D+.09,2.62,2*W,.03,.55,dindin,0);kotak(0,D+.07,2.58,2*W,.06,.05,kayu,.01)
CY=3.05
kotak(0,CY+.32,0,4.6,.62,.34,kayu,.01)
for i in range(6):panel(-1.92+i*.768,.04,.72,.27,kayu,CY+.005)
kotak(0,CY+.32,.34,4.6,.62,.035,marmer,.008);kotak(0,CY+.36,1.16,4.6,.6,.04,marmer,.01)
kotak(0,CY+.02,.375,4.56,.008,.80,kaca(),0)
for x in(-2.29,2.29):kotak(x,CY+.32,.375,.02,.6,.79,emas,.004)
kotak(0,CY+.02,1.145,4.6,.025,.025,emas,.005);kotak(0,CY+.60,.375,4.56,.02,.79,mat('cermin','#f1dfb8',.5),0)
HG=dict(croissant='28',cromboloni='42',kubus='45',crookie='39',painchoco='32',fraise='48',dubai='55',shio='24',canele='26')
A=['croissant','cromboloni','fraise','kubus','dubai','painchoco','crookie','canele','shio']
for lt,z in enumerate((.376,.645,.90)):
    if lt:kotak(0,CY+.33,z-.012,4.5,.42,.012,kaca(),0);kotak(0,CY+.12,z-.014,4.5,.012,.016,emas,.003)
    for j in range(12):
        n=((A[2:]+A[:2]+A[4:] if lt==0 else A[5:]+A[1:]+A[:3]) if lt!=1 else ['shio','painchoco','canele','kubus','fraise','croissant','cromboloni','dubai','crookie','canele','painchoco','kubus'])[j%16];cx=-2.05+j*.373;kotak(cx,CY+.31,z,.33,.40,.012,emas if lt else marmer,.004)
        lonjong=n in('croissant','crookie','fraise','dubai','painchoco','shio')
        for a in((-.09,.0,.09) if lonjong else (-.085,.085)):
            for b in((.0,.19) if lonjong else (-.02,.10,.22)):
                sajikan(n,cx+a*(1 if lonjong else 1),CY+.21+b+(0 if lonjong else -.02),z+.013,(1.45 if lonjong else r.random()*6)+r.uniform(-.09,.09),.8 if n=='cromboloni' or n=='kubus' else .86 if lonjong else .92)
        kotak(cx,CY+.075,z,.10,.004,.055,kertas,0);teks(HG[n],cx,CY+.0725,z+.029,.043,mat('tinta','#5c0f20',.6),'albertsans_AlbertSans.ttf',.0004)
    lampu((0,CY+.10,z+.235),(0,CY+.34,z),6,(4.4,.04),(1,.87,.70))
kotak(0,CY+.05,1.128,4.5,.03,.012,hangat,0)
# meja kasir: keranjang, kue, stoples
for x,n in((-1.7,'wicker_basket_01'),(1.75,'wicker_basket_02')):
    model(n,(x,CY+.36,1.2),.3,.9)
for i in range(7):sajikan('baguette',1.62+i*.045,CY+.34+r.uniform(-.05,.05),1.38,r.uniform(1.3,1.8),1,0).rotation_euler=(r.uniform(-.1,.1),-1.15+r.uniform(-.1,.1),r.uniform(1.2,1.9))
model('wooden_cutting_board',(-.85,CY+.36,1.2),.2,1)
for i in range(3):sajikan('croissant',-.9+i*.1,CY+.33+.05*(i%2),1.235+.045*(i==1),1.1+i*.5)
model('strawberry_chocolate_cake',(.95,CY+.36,1.2),0,1)
# rak belakang penuh roti
for k,z in enumerate((1.35,1.82,2.29)):
    for s in(-1,1):
        kotak(s*1.95,D-.12,z,2.5,.38,.035,oak,.006)
        for a in(-1.1,1.1):kotak(s*1.95+a,D-.1,z-.16,.025,.3,.16,emas,.005)
        if k%2==0:
            for i in range(15):o=sajikan('baguette',s*1.95-1.06+i*.151,D-.1,z+.035,1.57+r.uniform(-.03,.03),.72)
            for i in range(14):o=sajikan('baguette',s*1.95-.99+i*.151,D-.1,z+.075,1.57+r.uniform(-.05,.05),.72)
        else:
            for i in range(9):sajikan(['croissant','kubus','canele'][i//3 if s<0 else 2-i//3],s*1.95-1+i*.25,D-.17,z+.035,r.uniform(.2,.8),1.15);sajikan(['croissant','kubus','canele'][i//3 if s<0 else 2-i//3],s*1.95-.9+i*.25,D-.04,z+.035,r.uniform(.2,.8),1.15)
# papan menu
kotak(0,D+.06,1.42,1.12,.03,1.05,papan,.004)
for a,b,c,d in((0,1.40,1.18,.03),(0,2.46,1.18,.03)):kotak(a,D+.04,b,c,.05,d,oak,.005)
for x in(-.58,.58):kotak(x,D+.04,1.4,.03,.05,1.09,oak,.005)
tk='albertsans_AlbertSans.ttf';teks('Renyah',0,D+.04,2.33,.17,kuning,tebal=.001)
for i,(a,b) in enumerate((('Croissant','28'),('Cromboloni','42'),('Croissant kubus','45'),('Crookie','39'),('Dubai pistache','55'),('Shio pan','24'))):
    z=2.17-i*.118;teks(a,-.48,D+.04,z,.075,kertas,tk,.001,al='LEFT');teks(b,.48,D+.04,z,.075,kuning,tk,.001,al='RIGHT')
# lampu gantung
for x in(-1.5,0,1.5):
    kotak(x,2.3,2.35,.01,.01,.85,hitam,0);bpy.ops.mesh.primitive_uv_sphere_add(radius=.17,location=(x,2.3,2.25),segments=48,ring_count=24);o=bpy.context.object;o.data.materials.append(emas);bm=o.data
    for p in bm.polygons:p.use_smooth=True
    q=o.modifiers.new('b','BOOLEAN');bpy.ops.mesh.primitive_cube_add(size=1,location=(x,2.3,1.75));c=bpy.context.object;q.object=c;q.operation='DIFFERENCE';c.hide_render=True;c.hide_viewport=True;q2=o.modifiers.new('s','SOLIDIFY');q2.thickness=.006
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.055,location=(x,2.3,2.25));bpy.context.object.data.materials.append(bohlam);lampu((x,2.3,2.19),(x,2.3,0),26,.06,(1,.78,.5),'POINT')
lampu((0,1.6,3.1),(0,2.6,0),95,(5,2.4),(1,.88,.70));lampu((0,D-1.1,3.0),(0,D,1.7),42,(5,.3),(1,.86,.66))
# langit pagi
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;n=w.node_tree;e=n.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(B+'h/konigsallee.hdr');mp=n.nodes.new('ShaderNodeMapping');tc=n.nodes.new('ShaderNodeTexCoord');mp.inputs['Rotation'].default_value=(0,0,float(os.environ.get('ROT','1.2')));n.links.new(tc.outputs['Generated'],mp.inputs[0]);n.links.new(mp.outputs[0],e.inputs[0]);n.links.new(e.outputs[0],n.nodes['Background'].inputs[0]);n.nodes['Background'].inputs[1].default_value=float(os.environ.get('LANGIT','.8'))
l=bpy.data.lights.new('m','SUN');l.energy=float(os.environ.get('SURYA','4.4'));l.angle=.02;l.color=(1,.82,.6);o=bpy.data.objects.new('m',l);o.rotation_euler=Vector((-.62,.75,-.5)).to_track_quat('-Z','Y').to_euler();COL.objects.link(o)
# tulisan kapur di papan jalan
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();kp=mat('kapur','#fff3dc',.9);arah=PT.matrix_world.to_3x3()@Vector((0,1,0));arah.normalize();ps=PT.matrix_world@Vector((0,0,.62))
def tembak(dx,z):
    sm=PT.matrix_world.to_3x3()@Vector((1,0,0));sm.normalize();a=ps+sm*dx;a.z=z;return S.ray_cast(dg,a-arah*.8,arah)
ok,h1,nn,*_=tembak(0,.62)
if ok:
    if nn.y>0:nn=-nn
    kx=Vector((0,0,1)).cross(nn).normalized();ky=nn.cross(kx).normalized();from mathutils import Matrix
    for s,dy,u,f in(('Cromboloni',.17,.105,'bagelfatone_BagelFatOne-Regular.ttf'),('pistache',.06,.105,'bagelfatone_BagelFatOne-Regular.ttf'),('keluar jam 11',-.08,.07,'albertsans_AlbertSans.ttf'),('biasanya habis jam 12',-.18,.05,'albertsans_AlbertSans.ttf')):
        o=teks(s,0,0,0,u,kp,f,.0005);o.matrix_world=Matrix.Translation(h1+nn*.006+ky*dy)@Matrix((kx,ky,nn)).transposed().to_4x4()
print('papan',ok,h1,nn)
d=bpy.data.cameras.new('c');K=bpy.data.objects.new('c',d);COL.objects.link(K);S.camera=K;d.clip_start=.02
def jalur(t):
    """t 0..1: dari seberang jalan, lewat pintu, berhenti di depan etalase."""
    ss=lambda a,b:(lambda x:x*x*(3-2*x))(max(0,min(1,(t-a)/(b-a))))
    y=-7.4+9.55*(ss(0,1)*.55+t*.45);z=1.62-.12*ss(.3,.7)-.30*ss(.65,1);tz=2.05-.35*ss(0,.45)-.80*ss(.5,1);p=Vector((0,y,z));q=Vector((0,y+4,z+(tz-z)*4/max(1.2,(3.1-y)) if y<0 else tz));q=Vector((0,3.2,tz))
    K.location=p;K.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler();d.lens=25+4*ss(.6,1)
S.render.engine='CYCLES';c=S.cycles;c.use_denoising=True;c.use_adaptive_sampling=True;c.adaptive_threshold=.045;c.max_bounces=5;c.transparent_max_bounces=16;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=6;S.render.use_persistent_data=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=float(os.environ.get('EXP','.2'))
if __name__=='__main__':
    a=dict(x.split('=') for x in sys.argv[1:]);S.render.resolution_x=int(a.get('w',960));S.render.resolution_y=int(a.get('h',540));c.samples=int(a.get('spp',24));TEGAK=a.get('tegak')=='1';N=int(a.get('n',90));os.makedirs(a['ke'],exist_ok=True)
    for i in map(int,[x for x in a["f"].split(",") if x]) if ',' in a['f'] or a['f'].isdigit() else range(*map(int,a['f'].split(':'))):
        f=f"{a['ke']}/{i:03d}.png"
        if os.path.exists(f):continue
        jalur(i/(N-1))
        if TEGAK:t=i/(N-1);t=max(0,min(1,(t-.667)/.333));d.sensor_fit='VERTICAL';d.sensor_height=20.25;d.shift_x=.224*t*t*(3-2*t)
        S.render.filepath=f;bpy.ops.render.render(write_still=True);print('OK',i,flush=True)
