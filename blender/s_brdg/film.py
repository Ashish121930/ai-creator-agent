"""How They Dug Under a River: the Brooklyn Bridge caissons (Short)"""
import os,sys; DIR9=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,DIR9+'/../sk'); sys.path.insert(0,DIR9)
FPS=30
SH=dict(a1=('cais',0,2.95),a2=('cais',2.95,6.2),b1=('cup',6.2,8.05),b2=('cup',8.05,10.35),b3=('cup',10.35,14.0),b4=('cup',14.0,17.75),c1=('river',17.75,21.75),c2=('cais',21.75,24.15),c3=('cais',24.15,26.2),c4=('cais',26.2,28.45),c5=('cais',28.45,31.7),c6=('cais',31.7,34.4),c7=('cais',34.4,37.2),
d1=('dock',37.2,40.45),d2=('dock',40.45,43.2),d3=('knee',43.2,46.85),e1=('home',46.85,48.85),e2=('deck',48.85,52.15),f1=('river',52.15,54.7),f2=('river',54.7,56.35),f3=('river',56.35,58.68))
from sk import *
A=args(); JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; ANIM={}; EXPO=0.; RN=random.Random(12)
exec(open(DIR9+'/kit.py').read()); exec(open(DIR9+f'/set_{SET}.py').read())
run(A,SH,JOBS,ANIM,EXPO)
