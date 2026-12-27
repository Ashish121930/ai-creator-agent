import os; B=os.path.dirname(os.path.abspath(__file__))+'/../sk/'; VOICE=B+'voice/Short_04_door.mp3'; WORDS=B+'words/door.json'
MUSIC='/home/claude/audio_lib/Lex_Audio_Library/Music/Kevin_MacLeod_-_Hidden_Agenda.mp3'; FIX={}
LABELS=[(15.0,17.2,'8 PSI',430,170),(19.3,21.2,'20,000 lb',430,170),(41.7,43.4,'700 ft',430,170)]
def sound(m,s):
    m.add(0,s.rumble(5.5,110),.16)
    for i in range(3): m.add(.15+.48*i,s.thunk(120),.22)
    m.add(1.75,s.clack(1300),.45).add(3.35,s.clack(700),.6).add(3.4,s.metal((240,510,790),.9,5),.22).add(3.5,s.buzz(1.9,70),.07).add(5.5,s.whoosh(.6),.22).add(5.5,s.roar(2.2),.30).add(7.6,s.whoosh(.4),.16).add(7.7,s.boing(110),.18).add(9.6,s.whoosh(.4),.18).add(9.7,s.buzz(2.4,64),.08).add(10.6,s.thunk(100),.4).add(11.2,s.metal((240,510,790),.9,5),.16)
    m.add(12.3,s.whoosh(.5),.2).add(12.4,s.hiss(4.7,900,5000),.06); [m.add(13.45+.07*i,s.pop(300+40*i),.26) for i in range(5)]; m.add(14.75,s.whoosh(.5,300,1500),.10).add(17.3,s.whoosh(.4),.16); [m.add(17.65+.05*i,s.pop(330+40*i),.24) for i in range(8)]; m.add(19.3,s.thunk(60),.6)
    m.add(21.2,s.whoosh(.4),.14).add(22.4,s.thunk(110),.45).add(22.4,s.metal((300,620,940),.8,5),.14).add(23.6,s.whoosh(1.,200,1800),.30).add(24.9,s.whoosh(.4),.16).add(25.0,s.buzz(1.8,70),.07).add(26.85,s.liquid(3.2,20,300,800),.14); [m.add(27.35+.12*i,s.pop(380+50*i),.26) for i in range(3)]; m.add(28.7,s.boing(160),.28).add(30.1,s.whoosh(.4),.14).add(30.55,s.thunk(45),.9).add(30.62,s.thunk(52),.7)
    m.add(32.4,s.roar(2.8),.34).add(35.2,s.whoosh(.4),.12).add(35.3,s.hiss(1.6,900,5000),.08).add(37,s.roar(3.),.34).add(40,s.whoosh(.35),.12).add(41.1,s.clack(900),.55).add(42.2,s.roar(1.8),.34).add(42.55,s.thunk(70),.8).add(42.55,s.whoosh(.8,200,2600),.55).add(44.0,s.rumble(3.4,120),.5).add(44.28,s.thunk(60),.9).add(44.3,s.roar(3.1),.75).add(44.4,s.hiss(2.9,600,5200),.26)
    m.add(47.4,s.roar(2.9),.42).add(48.25,s.hiss(.5,1500,7000),.35).add(48.25,s.thunk(75),.5).add(50.3,s.whoosh(.4),.12).add(51.7,s.whoosh(.4),.14).add(52.1,s.metal((1300,2100),.4,9),.08).add(53.05,s.clack(1700),1.).add(53.05,s.metal((1700,2600,3900),.4,12),.18).add(54.3,s.whoosh(.6),.18).add(54.3,s.roar(3.6),.28)
