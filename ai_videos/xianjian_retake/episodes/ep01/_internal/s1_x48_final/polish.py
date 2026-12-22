from common_s import *
f=work/'assemble.py'
t=f.read_text('utf8')
t=t.replace("drop=C.put(fall,2.3,4.375","drop=C.put(fall,2.3,4.084").replace("drop-.16,2.14,2.26","drop-.16,2.14,1.984").replace("grab-.3,4.617,1.92,-29","grab-.3,4.617,1.92,-36")
t=t.replace("wake=C.put('g4',0,20,grade=bedroom,", """def push(n,amount,x=.5,y=.5):
    return f",scale=3200:1800:flags=bicubic,format=yuv444p,zoompan=z='1+{amount}*on/{n}':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}':d=1:s=1280x720:fps=24,format=yuv420p"
wake=C.put('g4',0,4.292,grade=bedroom,comment='攥空拳的梦话')
C.put('g4',4.292,8.083,grade=bedroom+push(91,.116,.54,.22),comment='顺反问向她推近。')
C.put('g4',8.083,20,grade=bedroom,""")
t=t.replace("stand=C.put('g5',1.085,12.96,", "stand=C.put('g5',1.085,5.042,").replace("mark(7,stand","""C.put('g5',5.042,6.542,grade=bedroom+push(36,.087,.4,.7),comment='推近柜边木剑，锁定木色。')
C.put('g5',6.542,12.96,grade='eq=saturation=.91:brightness=.008:contrast=1.014,colorbalance=rm=-.01:bm=.014',comment='顺嘴问娘。')
mark(7,stand""")
t=t.replace("hatch=C.put('g8',.33,16.71,grade='eq=saturation=.905:brightness=.004,colorbalance=rm=-.014:bm=.012,fade=t=out:st=16.08:d=0.29',comment='暗门前被叫住，压回木楔后出门。')-8/24","""grade='eq=saturation=.905:brightness=.004,colorbalance=rm=-.014:bm=.012'
hatch=C.put('g8',.33,9.708,grade=grade+push(225,.215,.48,.64),comment='靠近低声自语的伙计，停在被叫住的停顿。')-8/24
C.put('g8',9.708,16.71,grade=grade+',fade=t=out:st=6.71:d=0.29',comment='压回床脚木楔，出门。')""")
f.write_text(t,encoding='utf8')

