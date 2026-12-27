"""Pabrik kue: tiap fungsi mengembalikan objek Blender (satuan: 1 = 1 cm, alas di z=0)."""
import bpy,math,random,numpy as np
from mathutils import Vector
B='/home/user/roti/bahan/'
rng=np.random.default_rng(4)
PT=np.tile(rng.permutation(256),2);G3=rng.normal(size=(256,3));G3/=np.linalg.norm(G3,axis=1)[:,None]
def per(P):
    P=np.asarray(P,float);I=np.floor(P).astype(int);F=P-I;I&=255;W=F*F*F*(F*(F*6-15)+10);o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):
                h=PT[PT[PT[I[...,0]+a&255]+I[...,1]+b&255]+I[...,2]+c&255]
                g=(G3[h]*(F-np.array([a,b,c]))).sum(-1)
                o=o+g*np.where(a,W[...,0],1-W[...,0])*np.where(b,W[...,1],1-W[...,1])*np.where(c,W[...,2],1-W[...,2])
    return o*1.6
def fbm(P,n=4,g=.5):
    P=np.asarray(P,float);s=0;a=1;t=0
    for i in range(n):s=s+a*per(P*2**i+i*17.3);t+=a;a*=g
    return s/t
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def lin(h):
    h=h.lstrip('#');c=np.array([int(h[i:i+2],16)/255 for i in(0,2,4)]);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
RAMP=[(0,'#f6d88f'),(.18,'#efbd5a'),(.38,'#dd9729'),(.58,'#c0700f'),(.8,'#8a4207'),(1,'#4f2205')]
def panggang(t):
    t=np.clip(t,0,1);x=[a for a,_ in RAMP];C=np.array([lin(c) for _,c in RAMP]);return np.stack([np.interp(t,x,C[:,i]) for i in range(3)],-1)
def mix(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
from PIL import Image as _I
_t=np.asarray(_I.open(B+'m/croissant/textures/croissant_diff_4k.jpg').convert('RGB'),float)/255;_t=_t[int(.36*4096):int(.62*4096),int(.40*4096):int(.79*4096)]
_t=np.where(_t<=.04045,_t/12.92,((_t+.055)/1.055)**2.4)
from PIL import ImageFilter as _F
def _blur(a,k):
    out=np.empty_like(a)
    for i in range(3):out[...,i]=np.asarray(_I.fromarray(a[...,i].astype('f')).resize((a.shape[1]//k,a.shape[0]//k),_I.BOX).resize((a.shape[1],a.shape[0]),_I.BICUBIC))
    return out
_halus=np.clip(_t/np.maximum(_blur(_t,64),.02),.35,1.9);_kasar=np.clip(_blur(_t,4)/_t.mean((0,1)),.3,2.2)
def serat(u,v,C,kuat=.8,besar=.35,lebar=11.):
    """Serat kulit croissant asli dikalikan ke warna. u = melintang lapisan, v = searah lapisan (cm)."""
    H,W=_t.shape[:2];s=W/lebar;x=np.abs((np.asarray(u)*s)%(2*W)-W);y=np.abs((np.asarray(v)*s)%(2*H)-H);i=np.clip(y.astype(int),0,H-1);j=np.clip(x.astype(int),0,W-1);return C*_halus[i,j]**kuat*_kasar[i,j]**besar
def grid(P,C,nama,wrap=(0,0),mat=None):
    """P (nu,nv,3) dan warna (nu,nv,3) jadi mesh."""
    nu,nv=P.shape[:2];I=np.arange(nu*nv).reshape(nu,nv)
    if wrap[0]:I=np.vstack([I,I[:1]])
    if wrap[1]:I=np.hstack([I,I[:,:1]])
    F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
    return jala(P.reshape(-1,3),F,C.reshape(-1,3),nama,mat)
def jala(V,F,C,nama,mat=None):
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]];q=np.cross(b-a,c-a)
    if ((( a+b+c)/3-V.mean(0))*q).sum()<0:F=F[:,::-1]
    m=bpy.data.meshes.new(nama);n=len(F);k=F.shape[1];m.vertices.add(len(V));m.loops.add(n*k);m.polygons.add(n)
    m.vertices.foreach_set('co',V.astype('f').ravel());m.loops.foreach_set('vertex_index',F.astype('i').ravel());m.polygons.foreach_set('loop_start',np.arange(0,n*k,k,dtype='i'));m.polygons.foreach_set('use_smooth',np.ones(n,bool));m.update(calc_edges=True)
    a=m.color_attributes.new('w','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([C,np.ones((len(C),1))],1).astype('f').ravel())
    o=bpy.data.objects.new(nama,m);bpy.context.scene.collection.objects.link(o)
    if mat:m.materials.append(mat)
    return o
def bahan(nama,warna=None,kasar=.5,lapis=.3,sss=.12,benjol=.3,skala=6,bintik=.12,logam=0,radius=(.5,.2,.08),tembus=0,serat=(1,1,1)):
    if nama in bpy.data.materials:return bpy.data.materials[nama]
    m=bpy.data.materials.new(nama);m.use_nodes=True;t=m.node_tree;N=t.nodes;L=t.links.new;b=N['Principled BSDF'];I=b.inputs
    if warna is None:a=N.new('ShaderNodeVertexColor');a.layer_name='w';c=a.outputs[0]
    else:a=N.new('ShaderNodeRGB');a.outputs[0].default_value=(*lin(warna),1);c=a.outputs[0]
    tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=serat;L(tc.outputs['Object'],mp.inputs[0])
    def ns(s,d,r=.6):n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=r;L(mp.outputs[0],n.inputs[0]);return n
    n1=ns(skala,8);n2=ns(skala*.35,5)
    mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=1-bintik*1.6;mr.inputs[4].default_value=1+bintik;L(n1.outputs[0],mr.inputs[0])
    v=N.new('ShaderNodeVectorMath');v.operation='SCALE';L(c,v.inputs[0]);L(mr.outputs[0],v.inputs['Scale']);L(v.outputs[0],I['Base Color'])
    rr=N.new('ShaderNodeMapRange');rr.inputs[1].default_value=.35;rr.inputs[2].default_value=.65;rr.inputs[3].default_value=kasar*.75;rr.inputs[4].default_value=min(1,kasar*1.3);L(n2.outputs[0],rr.inputs[0]);L(rr.outputs[0],I['Roughness'])
    I['Metallic'].default_value=logam;I['Coat Weight'].default_value=lapis;I['Coat Roughness'].default_value=.22;I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=radius;I['Subsurface Scale'].default_value=.6;I['Transmission Weight'].default_value=tembus
    if benjol:
        n3=ns(skala*3.5,9,.65);u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=benjol;u.inputs['Distance'].default_value=.06;L(n3.outputs[0],u.inputs['Height']);L(u.outputs[0],I['Normal'])
    return m
kulit=lambda:bahan('kulit',kasar=.56,lapis=.14,skala=5,sss=.08,bintik=.06,benjol=.35)
def gabung(os,nama):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os:o.select_set(True)
    bpy.context.view_layer.objects.active=os[0];bpy.ops.object.join();o=os[0];o.name=nama;return o
def taruh(o):
    bpy.context.view_layer.update();z=min((o.matrix_world@v.co).z for v in o.data.vertices);o.location.z-=z;return o
def titik(o,n,cond=None,seed=1,jarak=0):
    if jarak:
        P,N=titik(o,n*14,cond,seed);K=[]
        for i,p in enumerate(P):
            if len(K)<n and all(((p-P[j])**2).sum()>jarak*jarak for j in K):K.append(i)
        return P[K],N[K]
    """Titik acak di permukaan objek: (posisi, normal)."""
    m=o.data;m.calc_loop_triangles();T=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',T);T=T.reshape(-1,3);V=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',V);V=V.reshape(-1,3)
    a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]];N=np.cross(b-a,c-a);A=np.linalg.norm(N,axis=1);N/=A[:,None]+1e-12;cen=(a+b+c)/3
    w=A*(cond(cen,N) if cond else 1);r=np.random.default_rng(seed);k=r.choice(len(T),n,p=w/w.sum());u,v=r.random((2,n));f=u+v>1;u[f]=1-u[f];v[f]=1-v[f]
    return a[k]+(b[k]-a[k])*u[:,None]+(c[k]-a[k])*v[:,None],N[k]
def bongkah(P,N,s0,s1,mat,nama,warna,seed=1,pipih=.7,tanam=.25,rinci=2,kasar=.35):
    """Remah, kacang, garam: bongkahan kecil tak beraturan yang menancap di permukaan."""
    r=np.random.default_rng(seed);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=rinci);o=bpy.context.object;V=np.array([v.co[:] for v in o.data.vertices]);F=np.array([p.vertices[:] for p in o.data.polygons]);bpy.data.objects.remove(o)
    Vs,Fs,Cs=[],[],[];W=np.array([lin(w) for w in warna])
    for i in range(len(P)):
        s=s0+(s1-s0)*r.random()**1.8;Q=V*(1+kasar*2*per(V*1.3+i*3.7))[:,None]*(r.random(3)*.5+.7)
        R=np.linalg.qr(r.normal(size=(3,3)))[0];Q=Q@R.T;n=N[i];h=Q@n;Q=Q-np.outer(h*(1-pipih),n)
        Vs.append(P[i]+Q*s+n*s*(pipih-tanam*2)*.6);Fs.append(F+len(V)*i);c=W[r.integers(len(W))]*(r.random()*.35+.8);Cs.append(np.tile(c,(len(V),1)))
    return jala(np.concatenate(Vs),np.concatenate(Fs),np.concatenate(Cs),nama,mat)

def croissant(nama='croissant',cerah=1.12):
    """Pindaian Poly Haven, siluetnya dihaluskan dan seratnya dinaikkan."""
    bpy.ops.import_scene.gltf(filepath=B+'m/croissant/croissant.gltf');o=[x for x in bpy.context.selected_objects if x.type=='MESH'][0];o.name=nama
    bpy.context.view_layer.objects.active=o;o.parent=None;o.scale=(100,)*3;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    w=o.modifiers.new('w','WELD');w.merge_threshold=.002;s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=4
    im=bpy.data.images['croissant_diff_4k'] if 'croissant_diff_4k' in bpy.data.images else next(i for i in bpy.data.images if 'diff' in i.name)
    tx=bpy.data.textures.new('t','IMAGE');tx.image=im;d=o.modifiers.new('d','DISPLACE');d.texture=tx;d.texture_coords='UV';d.strength=.16;d.mid_level=.55
    for q in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=q.name)
    m=o.data.materials[0];t=m.node_tree;N=t.nodes;b=next(n for n in N if n.type=='BSDF_PRINCIPLED');L=t.links.new;src=b.inputs['Base Color'].links[0].from_socket
    h=N.new('ShaderNodeHueSaturation');h.inputs['Hue'].default_value=.502;h.inputs['Saturation'].default_value=1.1;h.inputs['Value'].default_value=cerah;L(src,h.inputs['Color']);L(h.outputs[0],b.inputs['Base Color'])
    b.inputs['Coat Weight'].default_value=.3;b.inputs['Coat Roughness'].default_value=.25;b.inputs['Subsurface Weight'].default_value=.1;b.inputs['Subsurface Radius'].default_value=(.5,.2,.08);b.inputs['Subsurface Scale'].default_value=.5
    return taruh(o)

def lapis(s,tebal,P,geser=0):
    """Pola laminasi. s = jarak tegak lurus lapisan. Kembali: (tonjolan 0..1, tingkat matang 0..1)."""
    q=s+.55*fbm(P*[.2,.2,.2]+geser,3)+.13*fbm(P*.8+geser+5,3);k=q/tebal+.35*np.sin(q*1.3+geser);f=k-np.floor(k);i=np.floor(k)
    lb=.5+.5*np.clip(per(np.stack([i*.77+.3,0*i+geser,P[...,0]*.12+P[...,1]*.12],-1))*1.8,-1,1)
    w=.20+.62*lb;kul=sm(0,.09,f)*(1-sm(w,w+.16,f));g=k*6+1.2*fbm(P*1.2+geser,2);garis=.5+.5*np.sin(g*2*np.pi)
    r=kul+(1-kul)*(.18+.34*garis);return r,.70*kul+(1-kul)*(.05+.20*garis)+.12*lb*kul-.10*np.exp(-(f/.05)**2)

def kubus(nama='kubus',a=7.2):
    n=330;e=np.linspace(-1,1,n);U,W=np.meshgrid(e,e,indexing='ij');O=np.ones_like(U);objs=[]
    for ax,sg in[(0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)]:
        p=[None]*3;p[ax]=O*sg;p[(ax+1)%3]=U*sg;p[(ax+2)%3]=W;Q=np.stack(p,-1)
        r=.86;I=np.clip(Q,-r,r);D=Q-I;l=np.linalg.norm(D,axis=-1,keepdims=True);Nn=D/np.maximum(l,1e-9);S=(I+Nn*(1-r))*a/2
        S*=1+.018*fbm(S*.25+3,2)[...,None]
        sisi=1-sm(.75,.97,np.abs(Nn[...,2]));z=S[...,2]*.94+.75*np.sin(S[...,0]*.5+1)*np.cos(S[...,1]*.45)+.28*S[...,0]-.2*S[...,1]
        r1,m1=lapis(z,.85,S,2);r2,m2=lapis(S[...,0]*.75+S[...,1]*.66,1.9,S,9)
        t=r1*sisi+(.75+.25*r2)*(1-sisi);H=S+Nn*((t-.7)*.15+.05*fbm(S*1.6,4)*(1-.3*sisi))[...,None]
        tepi=sm(.35,1.,np.sort(np.abs(S)/(a/2),axis=-1)[...,1])            # rusuk lebih gosong
        T=(.10+m1*.66)*sisi+(.40+.24*m2)*(1-sisi)+.14*tepi+.24*fbm(S*.55,4)
        C=serat(np.where(sisi>.5,z,S[...,0]*.75+S[...,1]*.66),np.where(sisi>.5,S[...,0]-S[...,1],S[...,1]*.75-S[...,0]*.66),panggang(T))
        objs.append(grid(H,C,nama,mat=kulit()))
    return taruh(gabung(objs,nama))

def cakram(nama,R,H,puncak=True):
    """Gulungan pipih: profil diputar, muka atasnya spiral, sisinya garis laminasi."""
    nt=900;s=np.linspace(0,1,520);rr=1.0;L1=R-rr;L2=rr*np.pi/2;L3=H-2*rr;tot=2*L1+2*L2+L3;d=s*tot
    r=np.empty_like(d);z=np.empty_like(d);nr=np.empty_like(d);nz=np.empty_like(d)
    for i,x in enumerate(d):
        if x<L1:r[i],z[i],nr[i],nz[i]=x,H,0,1
        elif x<L1+L2:a=(x-L1)/rr;r[i],z[i],nr[i],nz[i]=L1+rr*math.sin(a),H-rr+rr*math.cos(a),math.sin(a),math.cos(a)
        elif x<L1+L2+L3:r[i],z[i],nr[i],nz[i]=R,H-rr-(x-L1-L2),1,0
        elif x<L1+2*L2+L3:a=(x-L1-L2-L3)/rr;r[i],z[i],nr[i],nz[i]=L1+rr*math.cos(a),rr-rr*math.sin(a),math.cos(a),-math.sin(a)
        else:r[i],z[i],nr[i],nz[i]=max(0,tot-x),0,0,-1
    th=np.linspace(0,2*np.pi,nt,endpoint=False);T,Ri=np.meshgrid(th,r,indexing='ij');Z=np.broadcast_to(z,T.shape);Nr=np.broadcast_to(nr,T.shape);Nz=np.broadcast_to(nz,T.shape)
    w=1+.02*np.sin(2*T+1)+.012*np.sin(3*T);S=np.stack([Ri*np.cos(T)*w,Ri*np.sin(T)*w,Z],-1);N=np.stack([Nr*np.cos(T),Nr*np.sin(T),Nz],-1)
    sisi=sm(.2,.8,Nr);r1,m1=lapis(Z*1.0+.3*np.sin(T*2),.8,S,4)
    p=1.25;k=(Ri+.18*fbm(S*.5,2))/p-T/(2*np.pi);f=k-np.floor(k);alur=np.exp(-((np.minimum(f,1-f))/.085)**2)*sm(.3,.9,Ri);r2,m2=lapis(Ri-T/(2*np.pi)*p,.21,S*1.3,1)
    h=(r1-.7)*.13*sisi+(-alur*.42+.05*r2+.13*np.sin(np.pi*f))*(1-sisi)+.045*fbm(S*1.5,4)
    M=(.12+.70*m1)*sisi+(.50+.16*m2-.42*alur)*(1-sisi)+.22*fbm(S*.5+2,4)+.12*Nr*Nz*2
    C=serat(np.where(sisi>.5,Z,Ri),T*R,panggang(M));return grid(S+N*h[...,None],C,nama,wrap=(1,0),mat=kulit())
def siram(nama,R,H,mat,tetes=9,seed=3,tebal=.32,isi=.93):
    """Saus kental di atas gulungan, turun jadi tetesan di pinggir."""
    r=np.random.default_rng(seed);nt=520;ns=200;th=np.linspace(0,2*np.pi,nt,endpoint=False);pj=np.zeros(nt)
    for i in range(tetes):
        c=2*np.pi*(i+.7*r.random())/tetes;l=.3+2.5*r.random()**1.2;wd=.10+.08*r.random();dd=np.abs((th-c+np.pi)%(2*np.pi)-np.pi);pj=np.maximum(pj,l*np.exp(-(dd/wd)**4))
    pj+=.35+.12*np.sin(th*3+1);L=(R-1)+np.pi/2+pj;s=np.linspace(0,1,ns);out=[];
    T,S=np.meshgrid(th,s,indexing='ij');D=S*L[:,None];L1=R-1
    a=np.clip(D-L1,0,np.pi/2);dn=np.maximum(D-L1-np.pi/2,0);rr=np.minimum(D,L1)+np.sin(a);z=H-1+np.cos(a)-dn
    sisa=(L[:,None]-D);tb=tebal*np.sqrt(np.clip(sisa/.32,0,1))*(1+.45*np.exp(-((sisa-.38)/.3)**2)*(dn>.2));tb=np.where(sisa<=1e-6,-.12,tb)
    w=1+.02*np.sin(2*T+1)+.012*np.sin(3*T);n=np.stack([np.sin(a)*np.cos(T),np.sin(a)*np.sin(T),np.cos(a)],-1);P=np.stack([rr*np.cos(T)*w,rr*np.sin(T)*w,z],-1)+n*(tb+.03*np.sin(rr*1.8+T*2)*(1-sm(L1-1.5,L1,D)))[...,None]
    return grid(P,np.ones_like(P),nama,wrap=(1,0),mat=mat)
def gumpal(nama,R,H,mat,ulir=7,putar=1.6):
    """Krim semprot bergerigi."""
    th=np.linspace(0,2*np.pi,360,endpoint=False);s=np.linspace(0,1,150);T,S=np.meshgrid(th,s,indexing='ij');r=R*np.sqrt(np.clip(1-S**1.7,0,1))*(1+.10*np.sin(S*np.pi*5));r=np.where(S>.9,r*(1-.35*(S-.9)/.1),r);g=1+.13*np.abs(np.sin(ulir*(T+S*putar*2)/1.0))-.06
    P=np.stack([r*g*np.cos(T),r*g*np.sin(T),H*S],-1);return grid(P,np.ones_like(P),nama,wrap=(1,0),mat=mat)
def pistachio():return bahan('pistachio','#8fa02c',kasar=.24,lapis=.55,sss=.22,benjol=.05,bintik=.05,radius=(.5,.6,.2))
def cokelat():return bahan('cokelat','#3a1a0d',kasar=.25,lapis=.5,sss=.05,benjol=.04,bintik=.05)
def krim():return bahan('krim','#fff1d2',kasar=.42,lapis=.15,sss=.5,benjol=.03,bintik=.02,radius=(1,.6,.3))
def kacang():return bahan('kacang',kasar=.6,lapis=.05,benjol=.4,skala=9)
def cromboloni(nama='cromboloni'):
    R,H=5.2,4.6;o=cakram(nama,R,H);g=siram(nama+'g',R,H,pistachio());c=gumpal(nama+'c',1.0,1.05,krim(),6);c.location=(0,0,H+.22)
    P,N=titik(g,150,lambda c,n:((n[:,2]>.75)&(np.hypot(c[:,0],c[:,1])>1.3)&(np.hypot(c[:,0]-1.2,c[:,1]+1.0)<3.3)).astype(float)+1e-9,1,.22);k=bongkah(P,N,.08,.33,kacang(),nama+'k',['#8a9a35','#a8b24c','#6f7d2a','#8b5a3a','#c0c266'])
    return taruh(gabung([o,g,c,k],nama))

def pain_choco(nama='painchoco',L=10.5,W=7.2,H=4.4):
    """Gulungan persegi: dua ujungnya memperlihatkan spiral lapisan dan batang cokelat."""
    nt=760;ns=420;t=np.linspace(0,2*np.pi,nt,endpoint=False);x=np.linspace(-1,1,ns);T,X=np.meshgrid(t,x,indexing='ij');e=.62
    cy=np.sign(np.cos(T))*np.abs(np.cos(T))**e;cz=np.sign(np.sin(T))*np.abs(np.sin(T))**(e*1.1);pinch=1-.10*np.abs(X)**5;perut=1+.05*np.cos(X*np.pi*.5)
    S=np.stack([X*L/2*(1+.03*cz),cy*W/2*pinch*perut,H/2+cz*H/2*pinch*perut],-1);N=np.stack([0*X,cy,cz],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9
    S[...,2]-=.55*np.exp(-(S[...,1]/.9)**2)*(cz>0)*(1-.3*np.abs(X))                       # lekuk di antara dua batang
    r2,m2=lapis(S[...,1]*.9+S[...,0]*.12,1.7,S,6);atas=sm(-.2,.6,N[...,2]);r1,m1=lapis(S[...,2]+.2*np.sin(S[...,0]*.5),.75,S,3);sis=1-atas
    uj=1-np.abs(X)**24;h=((r2-.7)*.11*atas+(r1-.7)*.13*sis+.07*fbm(S*.9,4))*uj-.28*np.abs(X)**40;M=(.44+.25*m2+.10*np.abs(X)**3)*atas+(.12+.62*m1)*sis+.26*fbm(S*.45+7,4)-.14*(S[...,2]<.5)
    C=serat(np.where(atas>.5,S[...,1]*.9,S[...,2]),S[...,0],panggang(M));os=[grid(S+N*h[...,None],C,nama,wrap=(1,0),mat=kulit())]
    for sg in(-1,1):                                                                     # muka ujung
        q=np.linspace(0,1,190);T2,Q=np.meshgrid(t[::2],q,indexing='ij');c2=np.sign(np.cos(T2))*np.abs(np.cos(T2))**e;s2=np.sign(np.sin(T2))*np.abs(np.sin(T2))**(e*1.1)
        E=np.stack([0*Q+sg*L/2,c2*W/2*.90*Q,H/2+s2*H/2*.90*Q],-1);E[...,2]-=.38*np.exp(-(E[...,1]/.9)**2)*(s2>0)*Q
        mid=np.minimum(np.hypot(E[...,1]-1.75,(E[...,2]-H*.47)*1.2),np.hypot(E[...,1]+1.75,(E[...,2]-H*.47)*1.2));k=(mid-.25*fbm(E*.8,3))/.36;f=k-np.floor(k);sel=np.exp(-((f-.5)/.24)**2)
        E[...,0]+=sg*(-.95*(1-Q**6)*.35+.30*sel-.42*(1-sel)*(1-Q**9)+.2*fbm(E*1.3,3));os.append(grid(E,panggang(.02+.34*sel+.45*Q**7+.10*fbm(E,3)),nama+'u',wrap=(1,0),mat=kulit()))
        for y in(-1.75,1.75):
            u=np.linspace(0,2*np.pi,60,endpoint=False);v=np.linspace(0,1,40);A,V=np.meshgrid(u,v,indexing='ij');rr=np.where(V<.8,1,np.sqrt(np.clip(1-((V-.8)/.2)**2,0,1)));P=np.stack([sg*(L/2-1+V*1.45),y+.62*np.cos(A)*rr*(1+.08*np.sin(3*A)),H*.47+.42*np.sin(A)*rr],-1);P+=.07*fbm(P*1.4,3)[...,None];os.append(grid(P,np.ones_like(P),nama+'k',wrap=(1,0),mat=cokelat()))
    return taruh(gabung(os,nama))

def shio(nama='shio',L=11.5):
    """Roti garam: gulungan lonjong, licin mentega, garam kasar di puncaknya."""
    nt=600;ns=900;t=np.linspace(0,2*np.pi,nt,endpoint=False);x=np.linspace(-1,1,ns);T,X=np.meshgrid(t,x,indexing='ij');b=np.array([-1,-.52,-.18,.18,.52,1]);a=np.abs(X)
    R=2.65*np.clip(1-a**2.9,0,1)**.55+.02;lk=X+.10*np.sin(T+.4);tp=0*X
    for c in(-.60,-.26,.26,.60):d=(lk-c)/.034;s=np.sign(c);tp+=-.34*np.exp(-d**2)+.24*np.exp(-((lk-c+s*.075)/.075)**2)
    tp*=np.clip(1-a**6,0,1);R=R+tp;S=np.stack([X*L/2,R*np.cos(T)*1.03,R*np.sin(T)*.86],-1);S[...,1]+=.9*X**2;N=np.stack([.35*X,np.cos(T),np.sin(T)],-1)
    S[...,2]=np.where(S[...,2]<-1.35,-1.35+(S[...,2]+1.35)*.25,S[...,2]);h=.035*fbm(S*.7,4);M=.40+.30*sm(-.3,1,np.sin(T))+tp*.55-.42*np.exp(-((np.sin(T)+.62)/.22)**2)+.16*fbm(S*.4,4)+.12*a**4
    C=serat(X*7,T*2.4,panggang(M),.45,.18);o=grid(S+N*h[...,None],C,nama,wrap=(1,0),mat=bahan('licin',kasar=.42,lapis=.28,sss=.12,benjol=.35,skala=5,bintik=.1))
    P,Nn=titik(o,130,lambda c,n:((n[:,2]>.72)&(np.abs(c[:,0])<3.2)&(np.abs(c[:,1])<1.3)).astype(float)+1e-9,5);g=bongkah(P,Nn,.05,.20,bahan('garam','#ffffff',kasar=.18,lapis=.4,sss=.4,benjol=.1,bintik=0,tembus=.35),nama+'g',['#ffffff'],pipih=.9,rinci=1)
    return taruh(gabung([o,g],nama))

def canele(nama='canele'):
    nt=720;s=np.linspace(0,1,420);H=5.2;pr=np.array([[0,H-.48],[.8,H-.42],[1.25,H-.14],[1.75,H],[2.15,H-.12],[2.35,H-.5],[2.45,H-1.3],[2.62,H-2.6],[2.8,1.0],[2.92,.45],[2.8,.1],[2.3,0],[0,.05]])
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(pr,axis=0).T))];q=s*d[-1];from_=lambda i:np.interp(q,d,pr[:,i]);r=np.convolve(np.pad(from_(0),9,'edge'),np.ones(19)/19,'valid');z=np.convolve(np.pad(from_(1),9,'edge'),np.ones(19)/19,'valid');r[0]=0;r[-1]=0
    T,R=np.meshgrid(np.linspace(0,2*np.pi,nt,endpoint=False),r,indexing='ij');Z=np.broadcast_to(z,T.shape);fl=.5+.5*np.cos(12*T);am=sm(1.0,2.2,R)*sm(0,.8,Z);g=fl**.7;R2=R*(1-.17*am*(1-g));S=np.stack([R2*np.cos(T),R2*np.sin(T),Z+.12*am*g*(Z>H-1)],-1)
    N=np.stack([np.cos(T),np.sin(T),0*T],-1);bl=fbm(S*1.1,4);S=S+N*(.05*bl)[...,None];M=.76+.30*bl+.10*sm(H-1.5,H,Z)-.14*g*am+.12*sm(1.2,0,Z)
    return taruh(grid(S,panggang(M),nama,wrap=(1,0),mat=bahan('karamel',kasar=.22,lapis=.9,sss=.05,benjol=.35,skala=5,bintik=.3)))

def baguette(nama='baguette',L=46):
    nt=420;ns=2400;T,X=np.meshgrid(np.linspace(0,2*np.pi,nt,endpoint=False),np.linspace(-1,1,ns),indexing='ij');a=np.abs(X);R=2.9*np.clip(1-a**7,0,1)**.5*(1-.22*a**2)+.01;S=np.stack([X*L/2,R*np.cos(T),R*np.sin(T)*.8],-1);N=np.stack([0*X,np.cos(T),np.sin(T)],-1)
    luka=0*X;bib=0*X
    for i in range(6):
        c=(i-2.5)*6.9;u=(S[...,0]-c);v=S[...,1]-u*.24;e=np.clip(1-(u/4.6)**2,0,1);w=1.0*np.sqrt(e)+1e-3;at=(np.sin(T)>.1);luka=np.maximum(luka,at*np.exp(-(np.abs(v)/w)**4)*(e>0));bib=np.maximum(bib,at*(e>0)*np.exp(-((v-w*1.02)/.22)**2)*sm(0,.3,e))
    fb=fbm(S*.8,5);sr=fbm(S*[.6,3,3],4);h=-.16*luka+.42*bib+.05*fb+.09*sr*luka;S2=S+N*h[...,None];S2[...,2]=np.maximum(S2[...,2],-1.75)
    M=.60+.2*np.sin(T)*.5+.2*fb-luka*(.34+.1*sr)+.32*bib;C=panggang(M);tp=sm(.02,.38,fbm(S*[.35,.9,.9]+11,5))*sm(.0,.7,np.sin(T))*(1-luka)*(1-bib);C=mix(C,lin('#f6ead2'),tp*.62)
    return taruh(grid(S2,C,nama,wrap=(1,0),mat=bahan('kerak',kasar=.62,lapis=.06,sss=.08,benjol=.5,skala=4)))

def stroberi(nama='stroberi',s=1.,potong=False,seed=1):
    nt,ns=200,160;T,Q=np.meshgrid(np.linspace(0,2*np.pi,nt,endpoint=False),np.linspace(0,1,ns),indexing='ij');z=1-Q*2;r=np.sqrt(np.clip(1-z*z,0,1))*(1.02+.33*z)*(1+.03*np.sin(3*T+seed));S=np.stack([r*np.cos(T),r*np.sin(T),z*1.28],-1)
    b=0*Q;ph=(1+5**.5)/2
    for i in range(130):
        zz=1-2*(i+.5)/130;tt=2*np.pi*i/ph;rr=math.sqrt(1-zz*zz);d=(r*np.cos(T)-rr*(1.02+.33*zz)*math.cos(tt))**2+(r*np.sin(T)-rr*(1.02+.33*zz)*math.sin(tt))**2+(1.28*(z-zz))**2;b=np.maximum(b,np.exp(-d/.0045))
    N=S/np.linalg.norm(S,axis=-1,keepdims=True);b1=sm(.25,.9,b);S=S+N*(-.07*b+.045*sm(.75,1,b))[...,None];C=mix(mix(np.broadcast_to(lin('#c4121c'),S.shape),lin('#e8543f'),sm(.6,1,z)*.8),lin('#e9b44c'),sm(.72,.86,b));m=bahan('stroberi',kasar=.25,lapis=.6,sss=.3,benjol=.05,bintik=.08,radius=(1,.15,.1))
    if potong:
        k=S[...,1]<0;S[...,1]=np.where(k,0,S[...,1]);rho=np.clip(np.hypot(S[...,0]/(1.05+.3*z),z),0,1);C=np.where(k[...,None],mix(mix(np.broadcast_to(lin('#ffe3d6'),S.shape),lin('#f0645a'),sm(.15,.75,rho)),lin('#cf1f22'),sm(.8,.97,rho)),C)
    o=grid(S*s,C,nama,wrap=(1,0),mat=m);return o
def setel(o,x,y,z,rx=0,ry=0,rz=0):
    o.location=(x,y,z);o.rotation_euler=(rx,ry,rz);bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);return o
def tinggi(o,x,y):
    ok,p,n,_=o.ray_cast(Vector((x,y,50)),Vector((0,0,-1)));return (p,n) if ok else (None,None)
def crookie(nama='crookie'):
    """Croissant dengan adonan kue kering cokelat di punggungnya."""
    o=croissant(nama);nx,ny=420,190;X,Y=np.meshgrid(np.linspace(-1,1,nx),np.linspace(-1,1,ny),indexing='ij');px=X*7.2;py=Y*2.6-.05;Z=np.full(X.shape,np.nan)
    for i in range(0,nx,3):
        for j in range(0,ny,3):
            p,_=tinggi(o,px[i,j],py[i,j])
            if p:Z[i:i+3,j:j+3]=p.z
    Z=np.where(np.isnan(Z),np.nanmin(Z),Z)
    for _ in range(14):Z=(Z+np.roll(Z,1,0)+np.roll(Z,-1,0)+np.roll(Z,1,1)+np.roll(Z,-1,1))/5
    G=np.stack([px,py,Z],-1);tp=1-(np.abs(X)**3.2+np.abs(Y)**3.2)-.5*fbm(G*.45,3);t=np.sqrt(np.clip(tp,0,.5)/.5);rt=fbm(G*.9+4,4);ret=np.exp(-(np.abs(per(G*[.55,.75,0]+9))/.05)**2)*t
    G[...,2]+=t*1.25+.26*rt*t-.20*ret-.35*(1-t);keep=tp>-.06
    C=mix(np.broadcast_to(lin('#cf9440'),G.shape),lin('#9c5a18'),sm(-.2,.5,rt+.35*(1-t)));C=mix(C,lin('#e8c184'),ret*.6)
    I=np.arange(nx*ny).reshape(nx,ny);F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4);F=F[keep.ravel()[F].all(1)];k=jala(G.reshape(-1,3),F,C.reshape(-1,3),nama+'a',bahan('kukis',kasar=.68,lapis=.03,sss=.12,benjol=.7,skala=5,bintik=.16))
    P,N=titik(k,40,lambda c,n:((n[:,2]>.6)&(np.abs(c[:,0])<5.7)&(np.abs(c[:,1])<2.0)).astype(float)+1e-9,8,1.05);b=bongkah(P,N,.32,.8,cokelat(),nama+'b',['#3a1a0d'],pipih=.65,tanam=.28,rinci=3,kasar=.3)
    P,N=titik(k,70,lambda c,n:(n[:,2]>.6).astype(float)+1e-9,3);r=bongkah(P,N,.04,.12,bahan('remah',kasar=.7,lapis=0,skala=9),nama+'r',['#d9a560','#b87434'],rinci=1)
    return gabung([o,k,b,r],nama)
def fraise(nama='fraise'):
    """Croissant dengan krim dan stroberi segar."""
    o=croissant(nama);os=[o];r=random.Random(6)
    for i in range(7):
        x=(i-3)*1.75;y=-.15+.22*(i%2);p,_=tinggi(o,x,y);c=gumpal(nama+'c',1.15,1.35,krim(),7);os.append(setel(c,x,y,p.z-.28,r.uniform(-.1,.1),r.uniform(-.1,.1),r.random()*6))
        s=stroberi(nama+'s',.86+.12*r.random(),i%2==1,i);os.append(setel(s,x+r.uniform(-.1,.1),y-.12,p.z+1.45,(math.pi+.35) if i%2==0 else math.pi-.75,r.uniform(-.3,.3),r.uniform(-.3,.3) if i%2 else r.random()*6))
    g=gabung(os,nama);P,N=titik(g,900,lambda c,n:((n[:,2]>.35)&(np.abs(c[:,0])<8)).astype(float)+1e-9,2);k=bongkah(P,N,.012,.035,bahan('gula','#ffffff',kasar=.9,lapis=0,sss=.2,benjol=0,bintik=0),nama+'g',['#fff'],rinci=1) if 0 else None
    return g
def pecah_pistachio(nama='dubai'):
    """Croissant cokelat pistachio dengan serat kataifi."""
    o=croissant(nama,.95);os=[o];r=random.Random(3)
    cu=bpy.data.curves.new('z','CURVE');cu.dimensions='3D';cu.bevel_depth=.17;cu.bevel_resolution=5;sp=cu.splines.new('NURBS');Q=[]
    for i in range(330):
        x=-7.6+15.2*i/329;y=1.95*math.sin(i*.62)*(1-abs(x/9.2)**2.4)+.15*math.sin(i*.9);p,_=tinggi(o,x,y)
        if p:Q.append((x,y,p.z+.03))
    sp.points.add(len(Q)-1)
    for a,b in zip(sp.points,Q):a.co=(*b,1)
    sp.use_endpoint_u=True;z=bpy.data.objects.new('z',cu);bpy.context.scene.collection.objects.link(z);bpy.context.view_layer.objects.active=z;bpy.ops.object.select_all(action='DESELECT');z.select_set(True);bpy.ops.object.convert(target='MESH');z=bpy.context.object;z.data.materials.clear();z.data.materials.append(cokelat());os.append(z)
    P,N=titik(o,240,lambda c,n:((n[:,2]>.55)&(np.abs(c[:,0])<6.6)&(np.abs(c[:,1])<1.7)).astype(float)+1e-9,4);os.append(bongkah(P,N+[0,0,.4],.09,.36,kacang(),nama+'k',['#8a9a35','#a8b24c','#6f7d2a','#8b5a3a','#c0c266'],tanam=.0))
    cu=bpy.data.curves.new('k','CURVE');cu.dimensions='3D';cu.bevel_depth=.045;cu.bevel_resolution=2
    for i in range(150):
        x=r.uniform(-5.5,5.5);y=r.uniform(-1.3,1.3);p,_=tinggi(o,x,y);a=r.random()*6.28;l=r.uniform(.5,1.4);sp=cu.splines.new('BEZIER');sp.bezier_points.add(2)
        for j,b in enumerate(sp.bezier_points):q=(j-1)*l/2;b.co=(x+q*math.cos(a),y+q*math.sin(a),p.z+.25+r.uniform(0,.35)+(.2 if j==1 else 0));b.handle_left_type=b.handle_right_type='AUTO'
    k=bpy.data.objects.new('k',cu);bpy.context.scene.collection.objects.link(k);bpy.context.view_layer.objects.active=k;bpy.ops.object.select_all(action='DESELECT');k.select_set(True);bpy.ops.object.convert(target='MESH');k=bpy.context.object;k.data.materials.clear();k.data.materials.append(bahan('kataifi','#d99a45',kasar=.5,lapis=.2,benjol=.1));os.append(k)
    return gabung(os,nama)
KUE=dict(croissant=croissant,cromboloni=cromboloni,kubus=kubus,crookie=crookie,painchoco=pain_choco,fraise=fraise,shio=shio,canele=canele,dubai=pecah_pistachio,baguette=baguette)

def studio(res=(1000,1000),samples=48,film=True):
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree;e=n.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(B+'h/brown_photostudio_02.hdr');mp=n.nodes.new('ShaderNodeMapping');tc=n.nodes.new('ShaderNodeTexCoord');mp.inputs['Rotation'].default_value=(0,0,2.2);n.links.new(tc.outputs['Generated'],mp.inputs[0]);n.links.new(mp.outputs[0],e.inputs[0]);n.links.new(e.outputs[0],n.nodes['Background'].inputs[0]);n.nodes['Background'].inputs[1].default_value=.7
    def lampu(p,t,w,sz,c):
        l=bpy.data.lights.new('l','AREA');l.energy=w;l.size=sz;l.color=c;o=bpy.data.objects.new('l',l);o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o)
    lampu((-26,30,34),(0,0,2),21000,13,(1,.93,.82));lampu((34,6,20),(0,0,2),7000,22,(1,.9,.78));lampu((6,-40,22),(0,0,2),4500,30,(1,.95,.9))
    s.render.engine='CYCLES';c=s.cycles;c.samples=samples;c.use_denoising=True;c.use_adaptive_sampling=True;c.adaptive_threshold=.02;c.max_bounces=6;s.render.resolution_x,s.render.resolution_y=res;s.render.film_transparent=film;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.05;s.render.use_persistent_data=True
def kamera(arah,jarak,target=(0,0,2),lensa=85):
    s=bpy.context.scene;d=bpy.data.cameras.new('c');d.lens=lensa;d.clip_start=.5;d.clip_end=5000;k=bpy.data.objects.new('c',d);s.collection.objects.link(k);s.camera=k;v=Vector(arah).normalized();k.location=Vector(target)+v*jarak;k.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();return k
def lantai():
    bpy.ops.mesh.primitive_plane_add(size=400);p=bpy.context.object;p.is_shadow_catcher=True;return p

def remah(P2,rx,rz,seed=0):
    """Irisan croissant: rongga pipih melingkar mengikuti gulungan. P2 (..,2) relatif ke pusat; kembali (kedalaman 0..1, warna)."""
    x,z=P2[...,0]/rx,P2[...,1]/rz;ra=np.sqrt(x*x+z*z);th=np.arctan2(z,x);S=np.stack([P2[...,0],P2[...,1],0*x+seed],-1)
    lil=ra*6.2-th/(2*np.pi)+.55*fbm(S*.55,3)
    n=lil;dmin=np.full(x.shape,9.);d2=np.full(x.shape,9.);i0=np.floor(n)
    R=np.random.default_rng(3)
    for di in(-1,0,1):
        L=i0+di;kel=np.maximum(3,np.floor(3+np.abs(L)*2.1));c=(th/(2*np.pi)+.5)*kel;c0=np.floor(c)
        for dj in(-1,0,1):
            C=np.mod(c0+dj,kel);h1=np.modf(np.abs(np.sin(L*127.1+C*311.7+seed)*43758.5))[0];h2=np.modf(np.abs(np.sin(L*269.5+C*183.3+seed)*21753.1))[0]
            u=(c-(c0+dj+.5+(h1-.5)*.8))*1.0;v=(n-(L+.5+(h2-.5)*.45))*1.25;d=np.sqrt(u*u+v*v);d2=np.where(d<dmin,dmin,np.minimum(d2,d));dmin=np.minimum(d,dmin)
    tepi=d2-dmin;dalam=sm(.05,.42,tepi)*(1-sm(.86,.97,ra));dalam*=.75+.35*fbm(S*1.4,3);return np.clip(dalam,0,1),ra
def belah(sisi=1,x0=-.4,nama='belah'):
    """Separuh croissant dengan penampang berongga."""
    o=croissant(nama);bpy.context.view_layer.objects.active=o;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.bisect(plane_co=(x0,0,0),plane_no=(1,.0,.0),clear_inner=sisi>0,clear_outer=sisi<0);bpy.ops.object.mode_set(mode='OBJECT')
    V=np.array([v.co[:] for v in o.data.vertices]);E=V[np.abs(V[:,0]-x0)<2e-3][:,1:];c=np.array([(E[:,0].max()+E[:,0].min())/2,(E[:,1].max()+E[:,1].min())/2]);th=np.arctan2(E[:,1]-c[1],E[:,0]-c[0]);k=np.argsort(th);r=np.hypot(*(E-c).T)
    nt,nr=1100,520;T=np.linspace(-np.pi,np.pi,nt,endpoint=False);rad=np.interp(T,th[k],r[k],period=2*np.pi)*1.012
    TT,Q=np.meshgrid(T,np.linspace(0,1,nr),indexing='ij');P2=np.stack([rad[:,None]*Q*np.cos(TT),rad[:,None]*Q*np.sin(TT)],-1);d,_=remah(P2,E[:,0].ptp()/2,E[:,1].ptp()/2) if hasattr(E,'ptp') else remah(P2,np.ptp(E[:,0])/2,np.ptp(E[:,1])/2)
    d=np.where(Q>.94,d*(1-Q)/.06,d);D=np.stack([x0+sisi*d*1.15,c[0]+P2[...,0],c[1]+P2[...,1]],-1);f=fbm(D*2.2,4);D[...,0]+=sisi*.05*f*(Q<.97)
    C=panggang(.02+.10*sm(.2,1,d)+.62*sm(.90,1,Q)+.10*f);C=mix(C,lin('#fbe2a0'),(1-sm(0,.35,d))*(1-sm(.88,.97,Q))*.62)
    g=grid(D,C,nama+'i',wrap=(1,0),mat=bahan('remah_dalam',kasar=.55,lapis=.12,sss=.35,benjol=.25,skala=6,bintik=.05,radius=(.8,.5,.2)));return o,g,c
