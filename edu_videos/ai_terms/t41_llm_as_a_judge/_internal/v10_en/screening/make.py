from speaker import here,lessons,prep,json
from pathlib import Path
import re,textwrap,html
from itertools import groupby
prep()
old=Path('../../v9/screening')
read=lambda f:(old/f).read_text('utf8')
s=read('player.html')
labels=['Why','Workflow','Failure modes','Better methods','Incident lab']
for a,b in [('zh-CN','en'),('谁来给 AI 打分？ · LLM as a Judge','LLM-as-a-Judge · Engineering lecture'),('V9 · AI 配音','English narration'),('五集对照表','Lab &amp; notes'),('谁来给 AI<br>打分？','LLM as<br>a Judge'),('LLM as a Judge　·　工程评测课','From a rubric to a release decision'),('开始观看','Play lecture'),('赢家会变吗？','ORDER EFFECT'),('播放','Play'),('暂停','Pause'),('重播','Replay'),('退出','Exit'),('上镜','Prev'),('下镜','Next'),('字幕','CC on'),('无字','CC off'),('速度','Speed'),('全屏','Fullscreen'),('整集进度','Seek'),('空格','Space'),('秒','s'),('音频尚未加载，请刷新再试','Reload to play audio'),('精简板书','Lab notes'),(' / 34',' / 35'),('33,last+1','34,last+1'),('Microsoft YaHei','Segoe UI'),('V9','V10')]:s=s.replace(a,b)
s=re.sub('const chapters=.*','const chapters='+json.dumps(labels),s)
s=s.replace('<button id="mode">Lab notes</button>','<a href="map.html" target="_blank" style="color:#82f5ce">Open lab ↗</a>')
s=s.replace('</style>\n<main>',"""#sub{font:500 2.5cqw/1.28 'Segoe UI',sans-serif;padding:0 3.9cqw .9cqw;text-wrap:balance}#title{font:650 3.7cqw/1.27 'Segoe UI';letter-spacing:-.025em}#note{font-size:1.89cqw}.panel .big{font-size:2.8cqw;letter-spacing:-.03em}.strip{font-size:2.08cqw}.panel .tail{font-size:2.12cqw}#cover h2{font:700 6.8cqw/.99 'Segoe UI';letter-spacing:-.04em}#cover p{margin:2cqw 0 4cqw}.flow{display:flex;gap:2.4cqw}.flow section{flex:1;padding:2cqw 1.3cqw;position:relative;background:#152a40;border-bottom:.38cqw solid var(--g);border-radius:1cqw}.flow section+section:before{content:'→';position:absolute;left:-2.2cqw;top:42%;font-size:1.95cqw;color:var(--g)}.flow strong{font-size:2.25cqw;display:block;margin:1.4cqw 0}.flow span{font-size:2cqw;color:var(--g)}#cover label{font-size:1.45cqw}#plot td{padding:.73cqw .5cqw}#plot .plotrow{grid-template-columns:23cqw auto 15cqw}#plot .plotrow strong{font-size:2.15cqw}#plot .panel small{font-size:1.68cqw}#film:before{opacity:.15}@media(max-width:650px){header span{font-size:10px}nav button{font-size:11px}header strong{font-size:13px}}
</style>
<main>""")
s=s.replace("Fullscreen进度","Fullscreen seek").replace('English narration','V10 · English narration')
art=read('art.js').split('function opening')[0]+Path('animate.js').read_text('utf8')
data=list(lessons())
boards=Path('boards.txt').read_text('utf8').strip().splitlines()
assert len(boards)==len(data)==35
t=0
for row,raw in zip(data,boards):
 vals=raw.split('|')
 row['board']=[vals[0],'|'.join(vals[1:-1]),vals[-1]]
 row.update(start=round(t,3),cues=[])
 t+=.38
 for sentence in re.split(r'(?<=[.?!]) +',row['text']):
  while len(sentence)>92:
   opts=[n for n,x in enumerate(sentence[:92]) if x==' ' and n>=40]
   j=min(opts,key=lambda n:(0 if sentence[n-1] in ',.' else 19)+abs(n-73))
   row['cues'].append([round(t,3),sentence[:j]])
   t+=len(sentence[:j].split())/2.52
   sentence=sentence[j+1:]
  row['cues'].append([round(t,3),sentence])
  t+=max(1.25,len(sentence.split())/2.52+.25)
 row.update(speech_end=round(t,3));t+=.58
 row['end']=round(t,3)
assert all(' '.join(x for _,x in row['cues'])==row['text'] for row in data)
from mix_en import assemble
t=assemble(data)
Path('timing.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
s=s.replace('<button id="cc">','<button id="inspect" hidden>View input &amp; output</button><button id="cc">').replace('<main>',Path('dialog.html').read_text('utf8')+'<main>').replace('  last=idx','  last=idx;openStep.hidden=idx<25;').replace('let last=-1',Path('inspect.js').read_text('utf8').replace('/*LAB*/',json.dumps(json.loads(Path('lab.json').read_text('utf8'))['steps']))+'\nlet last=-1')
Path('atlas.html').write_text(s.replace('/*ART*/',art).replace('/*LESSON*/',json.dumps(data,ensure_ascii=False)),'utf8')
print(t,[(r['i'],r['start']) for r in data if r['j']==1])
screen=read('screen.py').replace('8850','8851').replace("'/map.html'","'/map.html','/lab.json'").replace("{'.html':","{'.json':'application/json','.html':")
Path('screen.py').write_text(screen,'utf8')
