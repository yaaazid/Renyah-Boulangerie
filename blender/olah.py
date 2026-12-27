import glob,os,sys
from PIL import Image
from concurrent.futures import ProcessPoolExecutor as P
R='/home/user/roti/render/';W='/home/user/roti/web/img/'
def putar(f):
    n=os.path.basename(f)[2:-4];o=W+'putar/'+n+'.webp'
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f):return
    b=R+'putar/b_'+n+'.png'
    if not os.path.exists(b):return
    r=Image.open(f).convert('RGBA');a=Image.open(b).convert('RGBA').getchannel('A').resize(r.size,Image.BICUBIC).point(lambda v:int(v*.62));s=Image.new('RGBA',r.size,(58,22,8,0));s.putalpha(a)
    # tepi bingkai dipudarkan supaya bayangan tak terpotong
    import numpy as np
    A=np.asarray(a,float);h,w=A.shape;X,Y=np.meshgrid(np.linspace(-1,1,w),np.linspace(-1,1,h));q=np.clip((1-np.sqrt(X**2+(Y*1.0)**2))/.42,0,1);A=A*(q*q*(3-2*q));s.putalpha(Image.fromarray(A.astype('u1')))
    Image.alpha_composite(s,r).save(o,quality=82,alpha_quality=80,method=5)
def toko(f):
    o=W+('hp/' if '/hp/' in f else 'toko/')+f'{int(os.path.basename(f)[:-4]):02d}.webp';Image.open(f).convert('RGB').save(o,quality=80,method=5)
def atas(f):
    import numpy as np
    i=np.asarray(Image.open(f).convert('RGBA'),float);h,w,_=i.shape;k=int(w*.1);i=i[k:h-k,k:w-k].copy();h=i.shape[0]
    X,Y=np.meshgrid(np.linspace(-1,1,h),np.linspace(-1,1,h));q=np.clip((1-np.hypot(X,Y))/.3,0,1);q=q*q*(3-2*q);a=i[...,3]/255;bay=(a<.97)&(i[...,:3].max(-1)<40);A=np.where(bay,a*.62*q,a);i[bay,:3]=(58,22,8);i[...,3]=A*255
    Image.fromarray(i.round().astype('u1'),'RGBA').resize((480,480),Image.LANCZOS).save(W+'atas/'+os.path.basename(f)[:-4]+'.webp',quality=84,method=6)
if __name__=='__main__':
    os.makedirs(W+'putar',exist_ok=True);os.makedirs(W+'atas',exist_ok=True);os.makedirs(W+'toko',exist_ok=True);os.makedirs(W+'hp',exist_ok=True)
    with P(2) as p:list(p.map(putar,glob.glob(R+'putar/r_*.png')));list(p.map(atas,glob.glob(R+'atas/*.png')));list(p.map(toko,glob.glob(R+'toko/*.png')+glob.glob(R+'hp/*.png')))
    print(len(os.listdir(W+'putar')),len(os.listdir(W+'atas')));os.system('du -sh '+W+'*')
