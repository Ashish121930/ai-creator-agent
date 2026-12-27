"""There's No Oxygen in Your Oxygen Mask: 1-minute sample. python film.py --jobs "a1:0-9;b1:3" --w 1920 --spp 24 --out out"""
import argparse,os,sys,time
ap=argparse.ArgumentParser(); ap.add_argument('--jobs',required=True); ap.add_argument('--w',type=int,default=960); ap.add_argument('--spp',type=int,default=16); ap.add_argument('--out',default='prev'); A=ap.parse_args(); T00=time.time()
#   shot: set, start, end (seconds; the voice starts at 0)
SH=dict(a1=('cab',0,2.5),a2=('cab',2.5,4.9),a3=('cab',4.9,7.5),b1=('psu',7.5,10.2),b2=('psu',10.2,12.45),b3=('bench',12.45,14.45),b4=('bench',14.45,19.3),b5=('cab',19.3,21.15),b6=('bench',21.15,22.5),
c1=('cab',22.5,27.55),c2=('dark',27.55,30.0),c3=('cans',30.0,33.4),d1=('sky',33.4,36.45),d2=('sky',36.45,39.15),e1=('row',39.15,42.5),e2=('row',42.5,47.4),e3=('row',47.4,50.65),e4=('row',50.65,54.25),e5=('row',54.25,56.35),e6=('row',56.35,58.1),
e7=('row',58.1,60.6),e8=('row',60.6,64.1),f1=('row',64.1,65.6),f2=('row',65.6,69.0),f3=('row',69.0,71.1),f4=('row',71.1,75.2),f5=('row',75.2,78.5),f6=('row',78.5,80.8),
g1=('sky',80.8,83.9),g2=('high',83.9,87.9),g3=('cab2',87.9,91.6),h1=('cham',91.6,94.2),h2=('cham',94.2,97.0),h3=('cham',97.0,100.1),g4=('cab2',100.1,105.2),
i1=('psu',105.2,110.6),i2=('psu',110.6,114.1),i3=('cab2',114.1,117.4),i4=('bench',117.4,119.5),i5=('bench',119.5,124.3),
j1=('cut',124.3,127.5),j2=('cut',127.5,131.4),j3=('cut',131.4,134.8),j4=('cut',134.8,139.6),j5=('cut',139.6,145.2),
k1=('row',145.2,149.6),k2=('cab2',149.6,155.6),k3=('cut',155.6,160.8),k4=('high',160.8,163.4),k5=('cab2',163.4,166.0),k6=('high',166.0,170.8),
l1=('pit',170.8,173.4),l2=('pit',173.4,177.5),l3=('pit',177.5,181.7),l4=('pit',181.7,184.4),l5=('pit',184.4,188.1),
m1=('row',188.1,193.8),m2=('row',193.8,199.3),m3=('row',199.3,201.5),m4=('row',201.5,204.7),m5=('row',204.7,208.0),m6=('row',208.0,212.6),m7=('cab2',212.6,219.5),m8=('row',219.5,222.4),m9=('sky',222.4,225.4),
n1=('air',225.4,229.0),n2=('cab2',229.0,231.7),n3=('row',231.7,235.0),n4=('gate',235.0,237.9),n5=('row',237.9,239.8),n6=('cab2',239.8,246.6),n7=('air',246.6,252.5),
o1=('dark',252.5,256.4),o2=('psu',256.4,258.8),o3=('cans',258.8,265.1),o4=('cans',265.1,267.2),o5=('cans',267.2,271.5),o6=('cans',271.5,274.3),o7=('cans',274.3,280.7),
p1=('apron',280.7,285.6),p2=('cargo',285.6,292.0),q1=('shop',292.0,296.3),q2=('shop',296.3,299.5),q3=('shop',299.5,306.0),q4=('shop',306.0,308.3),q5=('shop',308.3,310.9),
q6=('cargo',310.9,314.3),q7=('cargo',314.3,317.8),q8=('cargo',317.8,321.7),q9=('cargo',321.7,326.0),q10=('cargo',326.0,328.1),r1=('glade',328.1,333.3),r2=('cargo',333.3,338.9),
s1=('cab2',338.9,342.3),s2=('psu',342.3,345.4),s3=('cab2',345.4,348.2),s4=('cab2',348.2,351.8),s5=('cut',351.8,357.6),t1=('end',357.6,361.6),t2=('end',361.6,365.9))
JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; assert all(SH[j[0]][0]==SET for j in JOBS)
from parts import *
ANIM={}; EXPO=.55; RN=random.Random(12)
def spark_mat(): return em('spark',(1,.72,.35),0.)
exec(open(HERE_+'/set_'+('cab' if SET in('cab','dark') else SET)+'.py').read())
r=S.render; r.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=A.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=float(os.environ.get('THR','.075')); c.adaptive_min_samples=int(os.environ.get('MINS','6')); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=10; c.sample_clamp_indirect=3; c.caustics_reflective=False; c.caustics_refractive=False; c.use_light_tree=False; r.use_persistent_data=False
r.resolution_x=A.w; r.resolution_y=round(A.w*804/1920/2)*2; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=EXPO
os.makedirs(A.out,exist_ok=True); print('built',round(time.time()-T00),flush=True)
for sh,fl in JOBS:
    _,t0,t1=SH[sh]; f0,f1=round(t0*24),round(t1*24); fr=[]
    for p in fl.split(','):
        if '-' in p: a,b=p.split('-'); fr+=range(int(a),min(int(b),f1-f0-1)+1)
        else: fr.append(int(float(p)*(f1-f0-1)) if '.' in p else int(p))
    for f in fr:
        T0=time.time(); t=(f0+f)/24; ANIM[sh](t,t-t0,(t-t0)/(t1-t0)); bpy.context.view_layer.update(); r.filepath=os.path.abspath(f'{A.out}/'+(f'{f0+f:05d}.png' if '-' in fl else f'{sh}_{f:03d}.png')); bpy.ops.render.render(write_still=True); print('frame',sh,f,round(time.time()-T0,1),'s',flush=True)
