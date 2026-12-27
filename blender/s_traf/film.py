"""Why the Light Will Not Change (Short)"""
import os,sys; DIR9=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,DIR9+'/../sk'); sys.path.insert(0,DIR9)
FPS=30
SH=dict(a1=('road',0,1.45),a2=('road',1.45,3.2),a3=('road',3.2,4.6),a4=('road',4.6,6.85),a5=('road',6.85,8.6),b1=('road',8.6,12.05),b2=('road',12.05,14.1),b3=('slab',14.1,18.0),b4=('road',18.0,21.5),b5=('slab',21.5,23.8),
c1=('slab',23.8,26.1),c2=('slab',26.1,28.15),c3=('slab',28.15,30.7),c4=('road',30.7,31.8),d1=('slab',31.8,35.6),d2=('slab',35.6,38.7),d3=('road',38.7,42.0),d4=('slab',42.0,43.7),d5=('road',43.7,46.0),e1=('road',46.0,47.7),e2=('road',47.7,50.5),e3=('road',50.5,54.9))
from sk import *
A=args(); JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; ANIM={}; EXPO=0.
exec(open(DIR9+f'/set_{SET}.py').read())
run(A,SH,JOBS,ANIM,EXPO)
