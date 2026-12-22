from pathlib import Path
rd=Path(__file__).resolve().parent
def doc(n):return (rd/(n+'13.py')).read_text('utf8')
def put(n,s):(rd/(n+'14.py')).write_text(s,'utf8')
s=doc('route').replace("out=rd/'mix13'","out=rd/'mix14'")
put('route',s)
s=doc('sound').replace('from route13','from route14')
a=doc('audioedit')
s=s.replace('def score(o):',a[a.index('def sub('):a.index('sf.write(')]+'def score(o):').replace(" sf.write(out/'score.wav'"," if not voiced:\n  assert o['frames']==5579 and o['split']==4046\n  prior=sf.read(rd/'mix13/dialogue.wav',dtype='float32')[0]\n  assert np.array_equal(prior,d)\n  cut(d)\n sf.write(out/'score.wav'")
put('sound',s)
for path in ['deliver','review','listen','publish','web','nav']:
 put(path,doc(path).replace('from route13','from route14').replace('from deliver13','from deliver14').replace('screen13_','screen14_').replace("'mix13","'mix14").replace('browser13','browser14').replace("'browser'+'13'","'browser'+'14'"))
from shutil import copy2
p=rd/'mix14';p.mkdir(exist_ok=True)
for z in ('all_raw.mp4','town_raw.mp4','edit.json'):copy2(rd/'mix13'/z,p/z)

