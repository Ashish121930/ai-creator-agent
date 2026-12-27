"""How a Gas Pump Knows You're Full (Short). python film.py --jobs "a1:0-9" --w 1080 --spp 24 --out out"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../sk'); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
FPS=30
SH=dict(a1=('car',0,2.4),a2=('noz',2.4,6.5),a5=('noz',6.5,8.5),a6=('noz',8.5,11.2),a7=('noz',11.2,14.7),b1=('noz',14.7,18.6),
c1=('noz',18.6,20.0),c2=('noz',20.0,23.0),c3=('noz',23.0,24.6),c4=('noz',24.6,27.3),c5=('noz',27.3,30.1),
d1=('noz',30.1,33.5),d2=('noz',33.5,35.0),d3=('noz',35.0,39.6),d4=('noz',39.6,41.3),d5=('noz',41.3,42.9),d6=('noz',42.9,46.1),e1=('noz',46.1,50.3),f1=('car',50.3,54.3),f2=('noz',54.3,57.2))
from nozzle import *
A=args(); JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; ANIM={}; EXPO=0.
exec(open(os.path.dirname(os.path.abspath(__file__))+f'/set_{SET}.py').read())
run(A,SH,JOBS,ANIM,EXPO)
