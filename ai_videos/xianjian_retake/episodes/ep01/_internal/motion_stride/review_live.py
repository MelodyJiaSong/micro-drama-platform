from montage import *
from align import han
from viewer import ask
from concurrent.futures import ThreadPoolExecutor
import difflib
ed=read(stage/'edl.json');digest=sha(movie)
assert read(stage/'qc.json')['sha']==digest
cue=ed['subs'];marks=ed['marks']
tag='stride_screen_'+digest[:12]
def dialogue():
 token='final_'+digest[:12]
 try:
  check=sluice_tools.voicecheck(token,movie)
  assert check
  actual=han(check['text']);expected=han(''.join(s[2]for s in cue))
  diffs=difflib.SequenceMatcher(None,expected,actual,autojunk=False)
  ops=[(a,expected[i:j],actual[x:y],i,x)for a,i,j,x,y in diffs.get_opcodes()if a!='equal']
  save(stage/'speechcheck.json',dict(movie=digest,source=token,words=actual,expected=expected,similarity=diffs.ratio(),differences=ops))
  print('ASR',round(diffs.ratio(),3),ops[:17],flush=True)
 except Exception as e:print('ASR pending',str(e)[:120],flush=True)
def independent():
 duration=ed['duration']
 wake=next(a['t']for a in marks if a['shot']=='st2')
 schedule=[('look%02d'%i,1,24*i,24,195,5)for i in range(math.ceil(duration/24))]
 schedule+=[('race',5,0,4,240,4),('flight',2,4,wake-4,213,6),('landing',4,wake-6,6.8,245,5)]
 def one(k):screen.sheet(movie,*k)
 with ThreadPoolExecutor(3)as workers:list(workers.map(one,schedule))
 for row in schedule:assert (t/'screen'/(row[0]+'.jpg')).is_file()
 summary='请作为本次唯一独立观众，以每秒一帧的完整顺序截图、开场加密抽帧和成片字幕检查短剧，重点看起跑上剑的惯性与双手、鬼婆出招、洞内飞行至撑地够剑，梦中威风到最后够不着的喜感、婶婶和亲情能否看懂。结合实际画面指出问题时间及有无阻止交导演审看的必修。这里没有声音，不能声称听过。不要调工具。320字以内。指纹 '+digest+'\n'+(stage/'zh.srt').read_text('utf8')
 ask(tag,summary,[t/'screen'/(row[0]+'.jpg') for row in schedule])
if __name__=='__main__':
 with ThreadPoolExecutor(2)as workers:
  x=workers.submit(dialogue);y=workers.submit(independent)
  x.result();y.result()

