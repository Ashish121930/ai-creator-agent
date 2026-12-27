import os; B=os.path.dirname(os.path.abspath(__file__))+'/../sk/'; VOICE=B+'voice/Short_01_helicopter.mp3'; WORDS=B+'words/helicopter.json'
MUSIC='/home/claude/audio_lib/Lex_Audio_Library/Music/Kevin_MacLeod_-_Hidden_Agenda.mp3'; FIX={}
def chop(s,d,f=2.15*4,lo=60,hi=900):
    import numpy as np
    x=s.bp(s.n(d),lo,hi); T=s.t(d); return s.fade(s.nz(x*(.25+.75*(.5+.5*np.sin(2*np.pi*f*1.3*T))**3)),.12,.2)
def sound(m,s):
    c=lambda d:chop(s,d)
    m.add(0,c(3.5),.40).add(0,s.whoosh(.7),.15).add(3.45,c(1.9),.20).add(3.95,s.whoosh(.5),.30).add(4.15,s.pop(420),.3).add(5.25,c(2.8),.42).add(5.6,s.buzz(1.2,90),.07).add(7.95,s.whoosh(.5),.2).add(8.3,s.thunk(120),.3).add(10.95,s.thunk(80),.6).add(10.95,s.buzz(.3,150),.12)
    m.add(12.0,s.whoosh(.6,200,1600),.28).add(12.0,c(3.),.50).add(14.95,c(2.6),.32).add(17.5,c(2.25),.45).add(19.72,s.roar(1.9),.95).add(19.72,s.thunk(46),1.).add(19.75,s.whoosh(1.5,200,1800),.5).add(20.1,s.whoosh(1.1,150,900),.3)
    m.add(21.75,s.whoosh(.35),.12).add(21.75,c(1.8),.16).add(22.85,s.clack(800),.85).add(22.85,s.metal((420,900,1500),.6,7),.2).add(23.55,s.rumble(.7,120),.2).add(24.22,s.thunk(42),1.).add(24.22,s.roar(1.7),1.).add(24.25,s.hiss(1.6,900,7000),.18).add(26.12,s.roar(1.6),.8).add(26.12,s.thunk(50),.8); [m.add(26.2+.2*i,s.whoosh(.6,200-10*i,1500),.28) for i in range(6)]
    m.add(28.1,s.hiss(2.6,200,1200),.08).add(29.05,s.glass(),.5).add(29.05,s.thunk(100),.7).add(29.1,s.whoosh(.8),.35).add(30.75,s.hiss(.7,200,1200),.08).add(31.35,s.thunk(60),.8).add(31.35,s.roar(2.3),.75).add(31.35,s.hiss(2.2,700,6000),.2).add(33.6,s.whoosh(.7,150,1500),.4).add(33.7,s.thunk(75),.6).add(33.7,s.roar(3.3),.55).add(33.75,s.hiss(3.,700,6000),.14)
    m.add(37.95,s.whoosh(.4),.14).add(37.95,c(3.),.38).add(40.95,c(2.6),.36).add(43.5,s.whoosh(.5),.18).add(43.5,c(1.),.25).add(44.4,s.buzz(.2,90),.08).add(44.7,s.hiss(3.2,300,2200),.16).add(44.8,chop(s,3.1,5.),.24); [m.add(44.95+.09*i,s.pop(300+45*i),.14) for i in range(6)]; m.add(47.9,chop(s,2.7,5.5),.36).add(49.85,s.thunk(110),.4)
    m.add(50.6,s.whoosh(3.,120,700),.45).add(50.6,s.hiss(3.1,200,1100),.15).add(53.75,s.whoosh(.4),.14).add(53.75,c(1.75),.38).add(55.45,s.roar(1.1),.6).add(55.45,s.hiss(1.1,700,6000),.16).add(56.55,chop(s,1.2,6),.36).add(57.75,s.whoosh(.5),.2).add(57.75,c(1.45),.42)
