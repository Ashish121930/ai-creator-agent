import os; B=os.path.dirname(os.path.abspath(__file__))+'/../sk/'; VOICE=B+'voice/Short_08_gaspump.mp3'; WORDS=B+'words/gaspump.json'
MUSIC='/home/claude/audio_lib/Lex_Audio_Library/Music/Aaron_Kenny_-_The_Curious_Kitten.mp3'; FIX={}
def sound(m,s):
    m.add(0,s.liquid(2.4,30),.16).add(.3,s.whoosh(.5),.16)
    for t in(3.25,4.62,5.62): m.add(t,s.pop(380+60*t%200),.34).add(t+.42,s.thunk(150),.30).add(t+.42,s.buzz(.16,190),.08)
    m.add(6.15,s.whoosh(.4,200,1200),.2).add(6.5,s.whoosh(.95),.34).add(7.35,s.ding(1100),.13).add(8.45,s.whoosh(.35),.12).add(12.35,s.whoosh(.5,300,1500),.12).add(13.05,s.tick(2400),.25)
    m.add(14.7,s.liquid(3.9,34),.20).add(16.5,s.hiss(1.9,2500,9000),.045).add(18.95,s.whoosh(.75,180,2200),.30).add(18.95,s.metal(),.05).add(20,s.liquid(4.6,42,300,1100),.17).add(22,s.whoosh(.8,500,3500),.10).add(24.6,s.hiss(5.3,2600,9500),.065).add(27.3,s.whoosh(.6),.10).add(27.3,s.liquid(2.8,30),.10)
    m.add(30.1,s.liquid(5.,46,220,800,.5),.24).add(32.75,s.pop(200),.40).add(35,s.rumble(2.3,140),.30).add(37.18,s.boing(150),.26).add(37.18,s.thunk(95),.38).add(40.25,s.tick(1900),.30).add(41.47,s.clack(),.75).add(41.47,s.thunk(110),.45).add(41.62,s.metal((640,1010,1830,2900),.5,9),.10).add(43,s.whoosh(.8,200,1500),.12)
    m.add(46.1,s.liquid(2.6,44,240,850,.5),.22).add(48.28,s.splash(),.38).add(48.70,s.clack(1700),.55).add(50.3,s.whoosh(.5),.12).add(50.3,s.liquid(4,20,300,800),.09).add(55.95,s.whoosh(.6,180,2400),.32).add(56.05,s.metal(),.07)
