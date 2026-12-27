"""That Clicking Isn't the Chain (roller coaster Short)"""
import os,sys; DIR9=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,DIR9+'/../sk'); sys.path.insert(0,DIR9)
FPS=30
SH=dict(a1=('hill',0,1.9),a2=('hill',1.9,4.0),a3=('mech',4.0,6.95),a4=('mech',6.95,9.5),b1=('mech',9.5,11.6),b2=('mech',11.6,14.8),b3=('mech',14.8,17.6),b4=('mech',17.6,21.9),b5=('mech',21.9,24.5),
c1=('mech',24.5,27.0),c2=('mech',27.0,29.4),c3=('mech',29.4,31.8),c4=('mech',31.8,35.1),d1=('mech',35.1,38.0),d2=('mech',38.0,40.85),d3=('mech',40.85,43.5),e1=('hill',43.5,46.2),e2=('mech',46.2,48.0),e3=('hill',48.0,50.3),e4=('hill',50.3,52.55),f1=('mech',52.55,55.5),f2=('hill',55.5,59.2))
from sk import *
A=args(); JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; ANIM={}; EXPO=0.
exec(open(DIR9+'/common.py').read()); exec(open(DIR9+f'/set_{SET}.py').read())
run(A,SH,JOBS,ANIM,EXPO)
