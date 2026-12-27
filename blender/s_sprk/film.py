"""Every Movie Gets This Wrong (sprinkler Short)"""
import os,sys; DIR9=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,DIR9+'/../sk'); sys.path.insert(0,DIR9)
FPS=30
SH=dict(a1=('head',0,2.2),a2=('head',2.2,4.3),a3=('room',4.3,6.7),a4=('room',6.7,9.9),b1=('head',9.9,11.7),b2=('head',11.7,14.9),b3=('head',14.9,18.8),b4=('head',18.8,21.8),
c1=('head',21.8,25.1),c2=('head',25.1,27.1),c3=('head',27.1,31.2),c4=('head',31.2,33.5),c5=('head',33.5,35.1),c6=('head',35.1,36.3),c7=('head',36.3,38.2),
d1=('head',38.2,39.35),d2=('room',39.35,41.0),d3=('head',41.0,43.8),e1=('room',43.8,48.6),e2=('hotel',48.6,51.7),e3=('hotel',51.7,55.1),f1=('head',55.1,58.7))
from sk import *
A=args(); JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; ANIM={}; EXPO=0.
exec(open(DIR9+'/head.py').read()); exec(open(DIR9+f'/set_{SET}.py').read())
run(A,SH,JOBS,ANIM,EXPO)
