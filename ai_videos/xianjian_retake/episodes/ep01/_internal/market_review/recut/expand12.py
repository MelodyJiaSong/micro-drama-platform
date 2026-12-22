from pathlib import Path
rd=Path(__file__).resolve().parent
def doc(n):return (rd/(n+'12.py')).read_text('utf8')
def put(n,s):(rd/(n+'13.py')).write_text(s,'utf8')
s=doc('route').replace("out=rd/'mix12'","out=rd/'mix13'")
s=s.replace("shot(1,'院口遇见秀兰')","shot(1,'院口遇见秀兰','水从秀兰手里的布巾滴落。墙边两只木桶，逍遥从田边走来。')").replace("sound(10,27,499","sound(10,2,499").replace("seg(10,27,163)","seg(10,2,27,crop(672,16,342)+',eq=gamma=1.16');seg(10,27,163)")
s=s.replace(" boards(22,'又一声", """ # Second frame of the exit beat, silent. No extra line from the trader.
 raw=items1['s18_st15']['image']
 p=out/'ashore.mp4'
 ff('-loop',1,'-framerate',24,'-i',raw,'-frames:v',42,'-vf','scale=1280:720:flags=lanczos,setsar=1,format=yuv420p','-c:v','libx264','-crf',14,'-preset','veryfast','-threads',3,'-an',p)
 cuts.append(dict(ix=-1,at=u,count=42,path=rel(p),sha=sha(p),frames=[0,42],fx='',key='s18_st11_exit',board=raw,boardSHA=sha(raw)))
 u+=42
 boards(22,'又一声""")
s=s.replace("if m['shot']=='s21_st3':m['photoAt']=m['t']+1.98","if m['shot']=='s18_st11':m['photoAt']=m['end']-.83")
put('route',s)
s=doc('sound').replace('from route12','from route13')
s=s.replace("fx(10,.22,2.21,t(11)-1.1,-39,.55,.74)","fx(2,3.3,4.36,t(11)-.2,-39,.22,.4)")
s=s.replace("fx(10,.11,2.21,t(22)+2.86,-44,.51,.65)","put(foley,t(22)+2.64,smooth(gain(filt(dec(have(11)['path'],2.91,1.01),105,4200),-45),.45,.37))").replace("fx(7,.05,1.28,t(22)+4.43,-46,.35,.47)","fx(7,.11,1.19,t(22)+3.22,-47,.36,.46)").replace("fx(17,.05,1.29,t(22)+5.03,-46,.56,.47)","fx(13,.22,1.46,t(22)+4.01,-48,.58,.58)")
s=s.replace("steps=dec(have(8)['path'])", """steps=dec(have(8)['path'])
 for j,(a,h) in enumerate([(.34,.61),(3.06,3.39),(2.01,2.34)]):
  x=steps[round(a*48000):round(h*48000)].copy()
  put(foley,t(22)-1.86+.46*j,smooth(gain(filt(x,100,3000),-39+j*.75),.023,.048))""")
s=s.replace("t(22)-.87+.265*j","t(22)-.61+.249*j")
put('sound',s)
put('deliver',doc('deliver').replace('from route12','from route13'))
put('listen',doc('listen').replace("parent/'mix12'","parent/'mix13'"))
put('review',doc('review').replace('from route12','from route13').replace('screen12_','screen13_').replace("for j in o['items']:","pairs.extend([(int(o['chapters'][1]['t']*24+5),'Buckets'),(round(o['chapters'][-1]['t']*24-66),'Wharf')])\nfor j in o['items']:"))

