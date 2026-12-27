import os; B=os.path.dirname(os.path.abspath(__file__))+'/../sk/'; VOICE=B+'voice/Short_11_traffic.mp3'; WORDS=B+'words/traffic.json'
MUSIC='/home/claude/audio_lib/Lex_Audio_Library/Music/Audionautix_-_Dark_Mystery.mp3'; FIX={}
def sound(m,s):
    m.add(0,s.rumble(8.6,85),.22).add(0,s.hiss(8.6,150,900),.03).add(.0,s.whoosh(.5),.12).add(3.3,s.whoosh(1.2,300,1500),.12).add(4.6,s.buzz(2.2,100),.05).add(8.7,s.whoosh(.8),.2).add(10.0,s.pop(420),.3).add(12.05,s.whoosh(.7),.14).add(12.95,s.pop(520),.3)
    m.add(14.1,s.whoosh(.5),.14).add(14.5,s.whoosh(.8,200,1500),.2).add(15.2,s.buzz(2.8,120),.055).add(18.0,s.whoosh(.4),.1).add(21.75,s.whoosh(.6,400,3000),.16).add(21.8,s.buzz(2,150),.05).add(23.5,s.rumble(2.6,130),.42).add(25.2,s.buzz(3,95),.09).add(25.4,s.boing(110),.12)
    m.add(28.3,s.whoosh(1.35,500,3600),.20).add(29.72,s.clack(1800),.45).add(29.75,s.ding(1500),.16).add(31.0,s.clack(1300),.35).add(31.0,s.ding(990),.13).add(31.7,s.rumble(1.7,130),.36).add(33.2,s.thunk(70),.2).add(35.6,s.tick(2600),.1); [m.add(35.6+.09*i,s.tick(3000),.07) for i in range(14)]
    m.add(38.9,s.rumble(2.5,130),.40).add(41.3,s.thunk(70),.25).add(42,s.buzz(1.7,95),.09).add(43.7,s.rumble(1.2,90),.2).add(44.15,s.clack(1300),.5).add(44.15,s.ding(1180),.22).add(44.7,s.rumble(1.6,190),.55).add(46,s.whoosh(.4),.14).add(48.3,s.whoosh(1.1),.18).add(49.2,s.pop(480),.28).add(50.5,s.rumble(4.4,85),.22)
