import json,os,sys,urllib.request as U
from concurrent.futures import ThreadPoolExecutor as P
def get(u,p=None):
    r=U.Request(u,headers={'User-Agent':'asset-fetch/1.0'})
    for n in range(4):
        try:
            d=U.urlopen(r,timeout=60).read();break
        except Exception as e:
            if n==3:print('GAGAL',u,e);return b'{}'
    if p:os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(d)
    return d
J=[]
def model(a):
    n,r=a;f=json.loads(get('https://api.polyhaven.com/files/'+n))
    r=r if r in f['gltf'] else sorted(f['gltf'])[0]
    g=f['gltf'][r]['gltf'];J.append((g['url'],f'm/{n}/{n}.gltf'))
    for k,v in g['include'].items():J.append((v['url'],f'm/{n}/{k}'))
def tex(a):
    n,r=a;f=json.loads(get('https://api.polyhaven.com/files/'+n))
    for k,o in(('Diffuse','d'),('nor_gl','n'),('Rough','r'),('Displacement','h')):
        if k in f:J.append((f[k][r]['jpg']['url'],f't/{n}_{o}.jpg'))
def hdr(a):
    n,r=a;f=json.loads(get('https://api.polyhaven.com/files/'+n));J.append((f['hdri'][r]['hdr']['url'],f'h/{n}.hdr'))
M=[('croissant','4k'),('hamburger_buns','2k')]+[(k,'1k') for k in 'carved_wooden_plate wooden_cutting_board wicker_basket_01 wicker_basket_02 standing_chalkboard_01 street_lamp_01 outdoor_table_chair_set_01 planter_box_01 shrub_01 shrub_02 tea_set_01 modern_ceiling_lamp_01 wooden_bowl_01 strawberry_chocolate_cake flower_gazania'.split()]
T=[(k,'2k') for k in 'flour macro_flour marble_01 long_white_tiles herringbone_parquet cobblestone_floor_08 oak_veneer_01 crepe_satin gingham_check hessian_230 kitchen_wood'.split()]
H=[(k,'2k') for k in 'brown_photostudio_02 photo_studio_loft_hall comfy_cafe konigsallee studio_country_hall'.split()]
with P(12) as p:
    list(p.map(model,M));list(p.map(tex,T));list(p.map(hdr,H));print(len(J));list(p.map(lambda j:get(*j),J))
