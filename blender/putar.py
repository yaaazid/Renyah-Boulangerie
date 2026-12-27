import sys,os,time;sys.path.insert(0,'/home/user/roti');from kue import *
from PIL import Image
O='/home/user/roti/render/putar/';os.makedirs(O,exist_ok=True);os.makedirs('/home/user/roti/render/atas',exist_ok=True);os.makedirs('/home/user/roti/bahan/kue',exist_ok=True)
AW=dict(croissant=.5,painchoco=.9,cromboloni=.3,kubus=.62,crookie=.5,fraise=.45,dubai=.5,shio=.6,canele=.2,baguette=.5)
for n in sys.argv[1].split(','):
    t0=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);studio((1000,820),24);o=KUE[n]();L=lantai();s=bpy.context.scene;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS');o.location.x=o.location.y=0;d=o.dimensions.length;z=o.dimensions.z
    if n!='baguette':
        kamera((0,-1,.52),d*2.75,(0,0,z*.44))
        ab=bahan('abu','#8a5a2a',benjol=0,sss=0,lapis=0);asli=list(o.data.materials);fr=[i for i in range(30)]
        for lap in('b','r'):
            c=s.cycles;L.hide_render=lap=='r'
            if lap=='b':
                s.view_layers[0].material_override=ab;o.visible_camera=False;s.render.resolution_x,s.render.resolution_y=250,205;c.samples=20;c.max_bounces=2
            else:s.view_layers[0].material_override=None;o.visible_camera=True;s.render.resolution_x,s.render.resolution_y=880,722;c.samples=14;c.max_bounces=4
            for i in fr:
                f=O+f'{lap}_{n}_{i:02d}.png'
                if os.path.exists(f):continue
                o.rotation_euler.z=AW[n]+i*2*math.pi/30;s.render.filepath=f;bpy.ops.render.render(write_still=True)
            print(lap,n,round(time.time()-t0),flush=True)
        L.hide_render=False;s.cycles.samples=24
    o.rotation_euler.z=dict(croissant=.5,painchoco=.6,shio=.6,crookie=.5,fraise=.5,dubai=.5).get(n,.3);s.render.resolution_x=s.render.resolution_y=640;kamera((0,-.12,1),d*2.9,(0,0,z/2));s.render.filepath=f'/home/user/roti/render/atas/{n}.png';bpy.ops.render.render(write_still=True)
    o.rotation_euler.z=0;m=o.modifiers.new('d','DECIMATE');m.ratio=.16;bpy.ops.object.modifier_apply(modifier='d')
    for x in list(s.objects):
        if x!=o:bpy.data.objects.remove(x)
    bpy.ops.wm.save_as_mainfile(filepath=f'/home/user/roti/bahan/kue/{n}.blend',compress=True);print('SELESAI',n,round(time.time()-t0),flush=True)
