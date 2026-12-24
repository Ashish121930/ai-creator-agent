"""Castle winter, 1-minute sample. python film.py --jobs "s1a:0,40;s3:5%%40" --w 1920 --spp 32 --out out"""
import argparse,os,sys
ap=argparse.ArgumentParser(); ap.add_argument('--jobs',required=True); ap.add_argument('--w',type=int,default=960); ap.add_argument('--spp',type=int,default=16); ap.add_argument('--out',default='prev'); ap.add_argument('--sim',action='store_true'); A=ap.parse_args()
#   shot: set, start, end (seconds of the film; voice starts at 0.8)
SH=dict(s1a=('hall',0,3.25),s1b=('hall',3.25,6.2),s2=('hall',6.2,8.9),s3=('hall',8.9,13.5),s4=('hall',13.5,18.1),s5a=('river',18.1,20.3),s5b=('river',20.3,24.5),s6=('bed',24.5,29.3),s7=('bed',29.3,30.95),s8=('keep',30.95,35.9),s9a=('keep',35.9,41.2),s9b=('keep',41.2,44.95),s10=('keep',44.95,51.3),s11=('window',51.3,61.0))
JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; assert all(SH[j[0]][0]==SET for j in JOBS)
if SET=='river': os.environ['FOG']='[.017,.027,.050]'; os.environ['FOGD']='[18,190,.90]'
if SET=='keep': os.environ['FOG']='[.026,.040,.072]'; os.environ['FOGD']='[45,260,.88]'
from common import *
SETUP={}; CAM={}; ANIM={}; EXPO=1.15; R=random.Random(1282)
def key(x,*K):
    """smooth keyframes ((t,value),...)"""
    if x<=K[0][0]: return K[0][1]
    for (a,p),(b,q) in zip(K[:-1],K[1:]):
        if x<=b: u=ease((x-a)/(b-a)); return p+(q-p)*u if not hasattr(p,'__len__') else tuple(m+(n-m)*u for m,n in zip(p,q))
    return K[-1][1]
exec(open(HERE_+'/set_'+SET+'.py').read())
r=S.render; r.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=A.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.transparent_max_bounces=20; c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=2; c.transmission_bounces=2; c.volume_bounces=0; c.sample_clamp_indirect=2; c.sample_clamp_direct=8; c.caustics_reflective=False; c.use_light_tree=True; r.use_persistent_data=True
r.resolution_x=A.w; r.resolution_y=round(A.w*804/1920/2)*2; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=EXPO
os.makedirs(A.out,exist_ok=True); print('built',round(time.time()-T00),flush=True)
for sh,fl in JOBS:
    _,t0,t1=SH[sh]; f0,f1=round(t0*24),round(t1*24); fr=[]
    for p in fl.split(','):
        if '%' in p: a,b=p.split('%'); fr+=[f for f in range(f1-f0) if (f+f0)%int(b)==int(a)]
        else: fr.append(int(float(p)*(f1-f0-1)) if '.' in p else int(p))
    for f in fr:
        T0=time.time(); t=f/24; SET in('river','keep') and ANIM[sh](t,f0+f); ANIM[sh](t,f0+f); r.filepath=os.path.abspath(f'{A.out}/'+(f'{f0+f:05d}.png' if '%' in fl else f'{sh}_{f:03d}.png')); bpy.ops.render.render(write_still=True); print('frame',sh,f,round(time.time()-T0,1),'s',flush=True)
