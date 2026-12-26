"""There's No Oxygen in Your Oxygen Mask: 1-minute sample. python film.py --jobs "a1:0-9;b1:3" --w 1920 --spp 24 --out out"""
import argparse,os,sys,time
ap=argparse.ArgumentParser(); ap.add_argument('--jobs',required=True); ap.add_argument('--w',type=int,default=960); ap.add_argument('--spp',type=int,default=16); ap.add_argument('--out',default='prev'); A=ap.parse_args(); T00=time.time()
#   shot: set, start, end (seconds; the voice starts at 0)
SH=dict(a1=('cab',0,2.5),a2=('cab',2.5,4.9),a3=('cab',4.9,7.5),b1=('psu',7.5,10.2),b2=('psu',10.2,12.45),b3=('bench',12.45,14.45),b4=('bench',14.45,19.3),b5=('cab',19.3,21.15),b6=('bench',21.15,22.5),
c1=('cab',22.5,27.55),c2=('dark',27.55,30.0),c3=('cans',30.0,33.4),d1=('sky',33.4,36.45),d2=('sky',36.45,39.15),e1=('row',39.15,42.5),e2=('row',42.5,47.4),e3=('row',47.4,50.65),e4=('row',50.65,54.25),e5=('row',54.25,56.35),e6=('row',56.35,58.1))
JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; assert all(SH[j[0]][0]==SET for j in JOBS)
from parts import *
ANIM={}; EXPO=.55; RN=random.Random(12)
def spark_mat(): return em('spark',(1,.72,.35),0.)
exec(open(HERE_+'/set_'+('cab' if SET in('cab','dark') else SET)+'.py').read())
r=S.render; r.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=A.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=float(os.environ.get('THR','.06')); c.adaptive_min_samples=int(os.environ.get('MINS','6')); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=10; c.sample_clamp_indirect=3; c.caustics_reflective=False; c.caustics_refractive=False; c.use_light_tree=False; r.use_persistent_data=False
r.resolution_x=A.w; r.resolution_y=round(A.w*804/1920/2)*2; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=EXPO
os.makedirs(A.out,exist_ok=True); print('built',round(time.time()-T00),flush=True)
for sh,fl in JOBS:
    _,t0,t1=SH[sh]; f0,f1=round(t0*24),round(t1*24); fr=[]
    for p in fl.split(','):
        if '-' in p: a,b=p.split('-'); fr+=range(int(a),min(int(b),f1-f0-1)+1)
        else: fr.append(int(float(p)*(f1-f0-1)) if '.' in p else int(p))
    for f in fr:
        T0=time.time(); t=(f0+f)/24; ANIM[sh](t,t-t0,(t-t0)/(t1-t0)); bpy.context.view_layer.update(); r.filepath=os.path.abspath(f'{A.out}/'+(f'{f0+f:05d}.png' if '-' in fl else f'{sh}_{f:03d}.png')); bpy.ops.render.render(write_still=True); print('frame',sh,f,round(time.time()-T0,1),'s',flush=True)
