"""Menyatukan gambar berurutan jadi satu berkas. Yang jarang-jarang ditaruh lebih dulu supaya cepat tampil."""
import json,struct,os,shutil
W='/home/user/roti/web/';N='croissant cromboloni kubus crookie painchoco fraise dubai shio canele'.split()
def pak(o,f,n,l):
    u=[];s=l
    while s:u+=[i for i in range(0,n,s) if i not in u];s//=2
    D=[open(f(i),'rb').read() for i in u];h=json.dumps([[i,len(d)] for i,d in zip(u,D)],separators=(',',':')).encode();open(W+'data/'+o,'wb').write(struct.pack('<I',len(h))+h+b''.join(D));print(o,os.path.getsize(W+'data/'+o)//1024,'KB')
G='/home/user/roti/gambar/'
for d in('putar','toko','hp'):
    if os.path.isdir(W+'img/'+d):shutil.rmtree(G+d,ignore_errors=True);shutil.move(W+'img/'+d,G+d)
for k in N:pak(k+'.pak.bin',lambda i:G+f'putar/{k}_{i:02d}.webp',30,8)
pak('toko.pak.bin',lambda i:G+f'toko/{i:02d}.webp',64,16);pak('hp.pak.bin',lambda i:G+f'hp/{i:02d}.webp',64,16);shutil.copy(G+'putar/croissant_00.webp',W+'img/cadangan.webp')
