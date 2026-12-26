"""Castle winter, 1-minute sample. python film.py --jobs "s1a:0,40;s3:5%%40" --w 1920 --spp 32 --out out"""
import argparse,os,sys
ap=argparse.ArgumentParser(); ap.add_argument('--jobs',required=True); ap.add_argument('--w',type=int,default=960); ap.add_argument('--spp',type=int,default=16); ap.add_argument('--out',default='prev'); ap.add_argument('--sim',action='store_true'); A=ap.parse_args()
#   shot: set, start, end (seconds of the film; voice starts at 0.8)
SH=dict(s1a=('hall',0,3.25),s1b=('hall',3.25,6.2),s2=('hall',6.2,8.9),s3=('hall',8.9,13.5),s4=('hall',13.5,18.1),s5a=('river',18.1,20.3),s5b=('river',20.3,24.5),s6=('bed',24.5,29.3),s7=('bed',29.3,30.95),s8=('keep',30.95,35.9),s9a=('keep',35.9,41.2),s9b=('keep',41.2,44.95),s10=('keep',44.95,51.3),s11=('window',51.3,61.0))
NEW=dict(h1=('keep2',35.6,40.2),x10=('keep2',49.25,55.6),
k1=('king',63.7,68.2),k2=('king',68.2,73.7),k4=('hall2',73.7,78.0),
p1=('pass',78.0,83.0),h2=('hall2',83.0,90.0),h3=('hall2',90.0,98.2),h4=('hall2',98.2,101.2),r1=('roof',101.2,105.2),
a1=('hall2',105.2,106.6),a2=('hall2',106.6,111.7),a3=('hall2',111.7,114.4),t1=('bell',114.4,119.9),a5=('bed2',119.9,125.0),a6=('hall2',125.0,129.9),
u1=('hall2',129.9,135.3),u2=('hall2',135.3,150.0),u3=('hall2',150.0,156.6),u4=('hall2',156.6,165.5),
l1=('keep2',165.5,169.3),l2=('bed2',169.3,175.8),l3=('keep2',175.8,180.7),l4=('bed2',180.7,184.4),l5=('bed2',184.4,191.0),
b1=('bed2',191.0,196.4),b2=('bed2',196.4,200.9),b3=('bed2',200.9,207.1),b4=('bed2',207.1,214.6),b5=('bed2',214.6,225.3),
c1=('bed2',225.3,229.9),c2=('gard',229.9,234.8),c3=('gard',234.8,238.3),c4=('gard',238.3,241.8),c5=('gard',241.8,244.4),
d1=('bed2',244.4,249.5),d2=('bed2',249.5,252.1),e1=('bed2',252.1,259.9),e2=('bed2',259.9,263.95),e3=('bed2',263.95,270.1),e4=('bed2',270.1,273.9),e5=('bed2',273.9,276.2),e6=('bed2',276.2,279.8),e7=('bed2',279.8,284.0),e8=('bed2',284.0,289.6),
f1=('hall2',289.6,293.1),f2=('hall2',293.1,298.2),g1=('igloo',298.2,304.9),g2=('igloo',304.9,309.7),g3=('igloo',309.7,316.6),
i1=('house',316.6,324.4),i2=('house',324.4,326.7),i3=('house',326.7,334.0),i4=('house',334.0,339.2),
m1=('roman',339.2,347.2),m2=('roman',347.2,350.9),m3=('bed2',350.9,354.8),z11=('window',58.1,59.6),n1=('bed2',354.8,358.7),n2=('sub',358.7,362.7),n3=('pyr',362.7,365.6))
OLDS=set(SH); SH.update(NEW)
JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; assert all(SH[j[0]][0]==SET for j in JOBS)
ISN=JOBS[0][0] in NEW
if SET in('roof','bell','gard','igloo','house'): os.environ['FOG']='[.021,.034,.062]'; os.environ['FOGD']='[30,220,.88]'
if SET=='pyr': os.environ['FOG']='[.30,.17,.12]'; os.environ['FOGD']='[30,190,.80]'
if SET=='sub': os.environ['FOG']='[.003,.016,.034]'; os.environ['FOGD']='[14,60,.97]'
if SET=='keep2': os.environ['FOG']='[.026,.040,.072]'; os.environ['FOGD']='[45,260,.88]'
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
if ISN: exec(open(HERE_+'/extra.py').read())
exec(open(HERE_+'/set_'+SET+'.py').read())
r=S.render; r.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=A.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.transparent_max_bounces=20; c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=2; c.transmission_bounces=2; c.volume_bounces=0; c.sample_clamp_indirect=2; c.sample_clamp_direct=8; c.caustics_reflective=False; c.use_light_tree=True; r.use_persistent_data=os.environ.get('PD','1')=='1'
r.resolution_x=A.w; r.resolution_y=round(A.w*804/1920/2)*2; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=EXPO
if os.environ.get('GPU'):   # NVIDIA GPU: OPTIX (fast ray tracing); ENG=EEVEE for the real-time engine
    P_=bpy.context.preferences.addons['cycles'].preferences; P_.compute_device_type=os.environ['GPU']; P_.get_devices()
    for d_ in P_.devices: d_.use=d_.type==os.environ['GPU']
    c.device='GPU'; c.denoising_use_gpu=True; print('devices',[(d_.name,d_.type,d_.use) for d_ in P_.devices],flush=True)
if os.environ.get('ENG')=='EEVEE':
    r.engine=[e for e in ('BLENDER_EEVEE','BLENDER_EEVEE_NEXT') if e in [i.identifier for i in r.bl_rna.properties['engine'].enum_items]][0]; S.eevee.taa_render_samples=A.spp; S.eevee.use_raytracing=True; S.eevee.use_shadows=True
os.makedirs(A.out,exist_ok=True); print('built',round(time.time()-T00),flush=True)
for sh,fl in JOBS:
    _,t0,t1=SH[sh]; f0,f1=round(t0*24),round(t1*24); fr=[]
    for p in fl.split(','):
        if '%' in p: a,b=p.split('%'); fr+=[f for f in range(f1-f0) if (f+f0)%int(b)==int(a)]
        elif '-' in p: a,b=p.split('-'); fr+=range(int(a),min(int(b),f1-f0-1)+1)
        else: fr.append(int(float(p)*(f1-f0-1)) if '.' in p else int(p))
    if ISN and 'RESET' in globals(): RESET()
    for f in fr:
        T0=time.time(); t=f/24; SET in('river','keep','keep2') and ANIM[sh](t,f0+f); ANIM[sh](t,f0+f); r.filepath=os.path.abspath(f'{A.out}/'+(f'{f0+f:05d}.png' if '%' in fl or '-' in fl else f'{sh}_{f:03d}.png')); bpy.ops.render.render(write_still=True); print('frame',sh,f,round(time.time()-T0,1),'s',flush=True)
