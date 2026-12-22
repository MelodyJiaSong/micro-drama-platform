from watch import tools
from room import *
from align import han,difflib
voicecheck=tools.voicecheck
tools.work=z
sheet=screen.sheet
from viewer import ask

ed=read(stage/'edl.json')
assert int(probe(movie)['streams'][0]['nb_frames'])==round(ed['duration']*24)
duration=ed['duration']
def speech():
 m=sha(movie);key='waterfall_'+m[:12]
 t=voicecheck(key,movie)
 assert t
 target=han(''.join(r[2] for r in ed['subs']))
 raw=han(t['text'])
 diff=difflib.SequenceMatcher(None,target,raw,autojunk=False)
 ops=[(tag,target[i:j],raw[l:k],i,l)for tag,i,j,l,k in diff.get_opcodes() if tag!='equal']
 print('comparing',round(diff.ratio(),3),ops,flush=True)
 save(stage/'speechcheck.json',dict(movie=m,source=key,words=raw,expected=target,similarity=diff.ratio(),differences=ops))
def audience():
 m=sha(movie)
 times={r['shot']:r['t']for r in ed['marks']}
 def block(n):sheet(movie,'rfinal%d'%n,1,26*n,26,200,5)
 n=math.ceil(duration/26)
 with ThreadPoolExecutor(3)as pool:list(pool.map(block,range(n)))
 sheet(movie,'rcave',2,0,times['st2'],213,6)
 sheet(movie,'rface',3,times['st19'],duration-times['st19'],205,5)
 brief='你是本版独立观众，仅依据真人片段的连续截图（约每秒一张），洞内与暗门的加密截图及成片字幕，评估是否能理解整场故事因果和人物的感情，愿不愿意看下去。留意老妪追击是否一直在后、空中绕柱躲岩石再失控、床脚开门、单杆、盖板放平。检查衣摆或环境是否仍像几何模型。标明秒数、是否有妨碍交给导演审看的必修。300字内。不要猜声音或声画同步，没有听声音。不调用工具，不读其他文件。成片指纹 '+m+'\n'+(stage/'zh.srt').read_text('utf8')
 ask('waterfall_view_'+m[:10],brief,[work/'screen'/('rfinal%d.jpg'%i)for i in range(n)]+[work/'screen/rcave.jpg',work/'screen/rface.jpg'])
if __name__=='__main__':
 with ThreadPoolExecutor(3)as pool:
  jobs=[]
  if 'check'in sys.argv:jobs.append(pool.submit(qc_edit.check,movie))
  if 'listen'in sys.argv:jobs.append(pool.submit(speech))
  if 'watch'in sys.argv:jobs.append(pool.submit(audience))
  for f in jobs:f.result()

