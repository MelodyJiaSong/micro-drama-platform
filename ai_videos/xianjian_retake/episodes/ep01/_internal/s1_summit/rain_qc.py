from rain_tools import *
from viewer import ask
movie=stage/'s1_storm_cut.mp4'
ed=read(stage/'edl.json')
assert int(probe(movie)['streams'][0]['nb_frames'])==round(ed['duration']*24)
duration=ed['duration']
def speech():
 m=sha(movie);key='storm_'+m[:12]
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
 sheet(movie,'rcave',3,times['st25'],min(12,times['st2']-times['st25']),222,5)
 sheet(movie,'rface',2,times['st16'],min(7,times['st17']-times['st16']),260,4)
 brief='你是本版独立观众，仅依据真人片段的连续截图（约每秒一张），洞内与举铲的加密截图及成片字幕，评估是否能理解整场故事因果和人物的感情，愿不愿意看下去。留意御剑起飞与追击、进洞擦壁、醒来与卧室道具、笑容和造型。标明秒数、是否有妨碍交给导演审看的必修。300字内。不要猜声音或声画同步，没有听声音。不调用工具，不读其他文件。成片指纹 '+m+'\n'+(stage/'zh.srt').read_text('utf8')
 ask('rain_view_'+m[:10],brief,[work/'screen'/('rfinal%d.jpg'%i)for i in range(n)]+[work/'screen/rcave.jpg',work/'screen/rface.jpg'])
if __name__=='__main__':
 with ThreadPoolExecutor(3)as pool:
  jobs=[]
  if 'check'in sys.argv:jobs.append(pool.submit(qc_edit.check,movie))
  if 'listen'in sys.argv:jobs.append(pool.submit(speech))
  if 'watch'in sys.argv:jobs.append(pool.submit(audience))
  for f in jobs:f.result()

