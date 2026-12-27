import os; B=os.path.dirname(os.path.abspath(__file__))+'/../sk/'; VOICE=B+'voice/Short_10_coaster.mp3'; WORDS=B+'words/coaster.json'
MUSIC='/home/claude/audio_lib/Lex_Audio_Library/Music/Aaron_Kenny_-_The_New_Order.mp3'; FIX={'rollercoaster':'roller coaster'}
CK=[.58,1.23,1.72]+[1.72+.60*i for i in range(1,27)]; CK=[c for c in CK if c<17.7]+[18.2,18.85,19.5,20.15,20.8,21.45,22.36,22.98,23.84]
def sound(m,s):
    for c in CK: g=.62 if (c<1.8 or 17.6<c<24.3) else .34; m.add(c,s.clack(1250),g).add(c,s.metal((740,1190,2050,3100),.3,16),.10*g*2)
    m.add(0,s.rumble(25.7,110),.22).add(0,s.hiss(4,300,1500),.03).add(4,s.whoosh(.4),.12).add(9.5,s.whoosh(.4),.12).add(11.6,s.whoosh(.9),.18).add(14.8,s.whoosh(.4),.1)
    m.add(25.72,s.metal((420,980,1730,2600),1.,4),.45).add(25.72,s.clack(700),.7).add(25.75,s.whoosh(.7,300,2600),.35).add(27.0,s.rumble(2.4,70),.35).add(29.1,s.thunk(62),.85).add(29.1,s.clack(700),.75).add(29.1,s.metal((360,810,1500,2300),.9,5),.28)
    [m.add(c+24,s.clack(1250),.42) for c in CK if 31.9<c+24<35.0]; m.add(35.1,s.whoosh(.6),.16).add(35.1,s.rumble(5.6,90),.13).add(42.62,s.whoosh(.2),.1).add(42.76,s.clack(900),.8).add(42.76,s.thunk(80),.5)
    [m.add(43.6+.3*i,s.clack(1250),.38) for i in range(4)]; m.add(46.2,s.whoosh(.7,200,900),.2).add(47.0,s.hiss(1.4,300,1400),.10).add(48.0,s.roar(4.6),.50).add(48.3,s.whoosh(2.2,200,1500),.35).add(50.3,s.whoosh(1.4,300,2500),.45).add(50.3,s.rumble(2.3,120),.5).add(54.30,s.clack(1250),.85).add(54.30,s.metal((740,1190,2050,3100),.8,5),.22)
    [m.add(c+50,s.clack(1250),.20) for c in CK if 55.6<c+50<59]
