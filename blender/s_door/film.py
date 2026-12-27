"""What If Someone Opens the Plane Door? (Short)"""
import os,sys; DIR9=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,DIR9+'/../sk'); sys.path.insert(0,DIR9)
FPS=30
SH=dict(a1=('gal',0,1.85),a2=('gal',1.85,4.0),a3=('gal',4.0,5.5),b1=('sky',5.5,7.6),b2=('gal',7.6,9.6),b3=('gal',9.6,12.3),c1=('sect',12.3,14.7),c2=('sect',14.7,17.3),c3=('face',17.3,21.2),c4=('sect',21.2,24.9),
d1=('gal',24.9,26.85),d2=('tub',26.85,30.1),d3=('face',30.1,32.4),e1=('sky',32.4,35.2),e2=('sect',35.2,37.0),e3=('land',37.0,40.0),e4=('cabin',40.0,42.2),e5=('land',42.2,44.0),e6=('cabin',44.0,45.4),e7=('cabin',45.4,47.4),e8=('land',47.4,50.3),
f1=('cabin',50.3,51.7),f2=('belt',51.7,54.3),f3=('sky',54.3,57.96))
from sk import *
A=args(); JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; ANIM={}; EXPO=0.; RN=random.Random(12)
exec(open(DIR9+'/door.py').read()); exec(open(DIR9+f'/set_{SET}.py').read())
run(A,SH,JOBS,ANIM,EXPO)
