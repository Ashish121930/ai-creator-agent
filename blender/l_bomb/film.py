"""Why Bomb Suits Leave Your Hands Bare (long, 16:9)"""
import os,sys; DIR9=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,DIR9+'/../sk'); sys.path.insert(0,DIR9); WIDE=True
FPS=24
SH=dict(a1=('town',0,2.2),a2=('suit',2.2,4.8),a3=('suit',4.8,7.5),b1=('town',7.5,13.3),b2=('town',13.3,18.6),b3=('town',18.6,22.5),b4=('town',22.5,26.1),b5=('town',26.1,32.4),b6=('town',32.4,35.6),b7=('town',35.6,38.5),b8=('town',38.5,40.2),
c1=('num',40.2,53.0),c2=('suit',53.0,56.1),c3=('suit',56.1,62.6),d1=('num',62.6,67.2),d2=('xray',67.2,75.1),d3=('xray',75.1,79.5),d4=('xray',79.5,83.2),d5=('xray',83.2,89.2),d6=('suit',89.2,95.5),d7=('chest',95.5,103.2),d8=('chest',103.2,108.2),
e1=('pool',108.2,114.9),e2=('pool',114.9,119.3),e3=('chest',119.3,126.2),e4=('chest',126.2,138.2),f1=('town',138.2,145.9),f2=('weave',145.9,151.0),f3=('weave',151.0,155.0),f4=('chest',155.0,161.3),f5=('chest',161.3,168.8),f6=('visor',168.8,176.6),
g1=('town',176.6,184.7),g2=('town',184.7,187.7),g3=('suit',187.7,196.5),h1=('flame',196.5,204.6),h2=('flame',204.6,209.1),h3=('num',209.1,212.1),h4=('suit',212.1,217.4),i1=('suit',217.4,224.0),i2=('suit',224.0,232.6),
j1=('suit',232.6,237.0),j2=('town',237.0,241.8),j3=('mitt',241.8,246.6),j4=('mitt',246.6,254.0),j5=('mitt',254.0,257.2),j6=('suit',257.2,265.0),j7=('hosp',265.0,274.3),j8=('hosp',274.3,283.0),
k1=('suit',283.0,287.1),k2=('town',287.1,292.1),l1=('city',292.1,302.0),l2=('room',302.0,308.2),l3=('city',308.2,312.0),l4=('room',312.0,318.6),l5=('room',318.6,327.6),l6=('num',327.6,332.5),m1=('suit',332.5,336.4),m2=('seat',336.4,341.2),m3=('gaug',341.2,343.41))
from sk import *
A=args(); JOBS=[j.split(':') for j in A.jobs.split(';') if j]; SET=SH[JOBS[0][0]][0]; ANIM={}; EXPO=0.; RN=random.Random(12)
exec(open(DIR9+'/../l_diver/kit.py').read()); exec(open(DIR9+'/kit.py').read()); exec(open(DIR9+f"/set_{SET}.py").read())
run(A,SH,JOBS,ANIM,EXPO)
