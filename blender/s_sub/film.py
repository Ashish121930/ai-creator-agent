"""How to Escape a Sunken Submarine (Short)"""
import os,sys; DIR9=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,DIR9+'/../sk'); sys.path.insert(0,DIR9)
FPS=30
SH=dict(a1=('sea',0,2.25),a2=('sea',2.25,4.0),a3=('trunk',4.0,5.75),a4=('trunk',5.75,7.55),a5=('trunk',7.55,11.75),b1=('trunk',11.75,15.05),b2=('trunk',15.05,18.05),b3=('trunk',18.05,19.85),b4=('trunk',19.85,21.6),b5=('trunk',21.6,25.35),b6=('trunk',25.35,28.5),b7=('trunk',28.5,30.45),b8=('trunk',30.45,31.45),b9=('sea',31.45,33.1),
c1=('sea',33.1,36.6),c2=('lung',36.6,39.6),c3=('lung',39.6,43.25),c4=('lung',43.25,45.85),d1=('sea',45.85,48.6),d2=('surf',48.6,50.75),d3=('surf',50.75,53.4),e1=('trunk',53.4,55.75),e2=('surf',55.75,58.8))
from sk import *
A=args(); JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; ANIM={}; EXPO=0.; RN=random.Random(12); os.environ['TMB']='40' if SET in('sea','surf') else '18'
exec(open(DIR9+'/kit.py').read()); exec(open(DIR9+f'/set_{SET}.py').read())
run(A,SH,JOBS,ANIM,EXPO)
