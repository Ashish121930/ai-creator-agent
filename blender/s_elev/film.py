"""What If the Elevator Cable Snaps? (Short)"""
import os,sys; DIR9=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,DIR9+'/../sk'); sys.path.insert(0,DIR9)
FPS=30
SH=dict(a1=('shaft',0,2.25),a2=('shaft',2.25,4.9),b1=('shaft',4.9,6.95),b2=('shaft',6.95,8.7),b3=('shaft',8.7,11.55),c1=('shaft',11.55,13.65),c2=('shaft',13.65,14.9),c3=('shaft',14.9,17.6),
d1=('gov',17.6,20.4),d2=('gov',20.4,22.7),d3=('shaft',22.7,24.2),d4=('wedge',24.2,27.4),d5=('wedge',27.4,30.6),d6=('shaft',30.6,32.0),e1=('esb',32.0,34.6),e2=('esb',34.6,37.8),e3=('gov',37.8,39.4),e4=('shaft',39.4,42.3),e5=('pit',42.3,44.7),
f1=('pit',44.7,48.8),f2=('pit',48.8,52.2),g1=('lobby',52.2,55.5),g2=('shaft',55.5,59.22))
from sk import *
A=args(); JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; ANIM={}; EXPO=0.
exec(open(DIR9+'/lift.py').read()); exec(open(DIR9+f'/set_{SET}.py').read())
run(A,SH,JOBS,ANIM,EXPO)
