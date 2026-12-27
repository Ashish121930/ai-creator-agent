"""The pizza man who invented the soft bulletproof vest (Short)"""
import os,sys; DIR9=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,DIR9+'/../sk'); sys.path.insert(0,DIR9)
FPS=30
SH=dict(a1=('bust',0,1.7),a2=('bust',1.7,4.45),a3=('bust',4.45,5.95),a4=('pizza',5.95,7.85),b1=('street',7.85,11.65),b2=('street',11.65,14.45),b3=('street',14.45,17.3),b4=('shop',17.3,20.0),c1=('bust',20.0,21.55),c2=('lay',21.55,25.0),d1=('lay',25.0,26.95),d2=('net',26.95,29.05),
d3=('weave',29.05,31.45),d4=('lay',31.45,34.05),d5=('lay',34.05,37.25),d6=('bust',37.25,39.1),e1=('shop',39.1,41.45),e2=('shop',41.45,43.4),e3=('shop',43.4,45.35),e4=('lay',45.35,46.85),e5=('sign',46.85,48.7),e6=('lay',48.7,51.85),f1=('shop',51.85,56.0),f2=('sign',56.0,57.6),f3=('bust',57.6,58.96))
from sk import *
A=args(); JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; ANIM={}; EXPO=0.; RN=random.Random(12)
exec(open(DIR9+'/kit.py').read()); exec(open(DIR9+f'/set_{SET}.py').read())
run(A,SH,JOBS,ANIM,EXPO)
