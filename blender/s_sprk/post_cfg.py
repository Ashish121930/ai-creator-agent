import os; B=os.path.dirname(os.path.abspath(__file__))+'/../sk/'; VOICE=B+'voice/Short_06_sprinkler.mp3'; WORDS=B+'words/sprinkler.json'
MUSIC='/home/claude/audio_lib/Lex_Audio_Library/Music/Kevin_MacLeod_-_Investigations.mp3'; FIX={}
LABELS=[(31.35,33.55,lambda t:f'{int(80+75*min(1,(t-31.35)/1.5))}°F',430,170),(46.35,48.45,'85%',430,190)]
def sound(m,s):
    m.add(.05,s.clack(2600),.28).add(.10,s.flame(4.1),.12).add(4.15,s.splash(),.35).add(4.3,s.hiss(2.7,900,7000),.26).add(4.3,s.liquid(2.7,60,500,1800),.12)
    for i in range(4): m.add(6.86+.11*i,s.clack(900+120*i),.22)
    m.add(7.0,s.hiss(2.9,1200,7000),.13).add(9.9,s.whoosh(.7),.22).add(11.7,s.whoosh(.4),.1).add(15.3,s.rumble(3.3,120),.24); [m.add(16.9+.1*i,s.pop(300+80*i),.22) for i in range(3)]; m.add(18.9,s.whoosh(.8),.18).add(18.8,s.liquid(3,16,160,420,.3),.14)
    m.add(25.0,s.flame(8.6),.15).add(24.95,s.clack(2600),.18).add(27.2,s.liquid(3.4,14,500,1300,0),.08).add(29.2,s.pop(700),.2).add(31.2,s.rumble(2.5,160),.22); [m.add(31.4+.15*i,s.tick(2300+60*i),.14) for i in range(10)]
    m.add(33.78,s.glass(),.62).add(33.78,s.thunk(120),.35).add(33.9,s.whoosh(.9,200,1500),.12).add(35.42,s.clack(1300),.4).add(35.5,s.hiss(2.7,800,7500),.34).add(35.5,s.splash(),.4).add(35.6,s.liquid(2.6,50,400,1500),.12).add(38.2,s.whoosh(.5),.14)
    [m.add(39.4+.42*i,s.beep(2900,.2,1,.05),.13) for i in range(4)]; m.add(41,s.flame(2.8),.17).add(43.8,s.flame(4.2),.20).add(45.25,s.glass(),.25).add(45.35,s.hiss(3.2,900,7000),.20).add(46.35,s.pop(520),.25)
    m.add(48.6,s.whoosh(.5,200,1200),.16).add(48.6,s.clack(3000),.25); [m.add(49.0+.63*i,s.tick(1500),.07) for i in range(4)]; m.add(52.55,s.glass(),.62).add(52.65,s.splash(),.45).add(52.7,s.hiss(2.4,800,7500),.30).add(52.7,s.liquid(2.4,55,400,1600),.12).add(55.1,s.whoosh(.4),.12).add(56.7,s.clack(2600),.2).add(56.75,s.flame(1.9),.12)
