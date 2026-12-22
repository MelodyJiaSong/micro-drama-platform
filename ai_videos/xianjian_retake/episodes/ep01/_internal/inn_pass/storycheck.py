from boards import *
from viewer import ask
from difflib import SequenceMatcher
report={};files=[];words=[]
for n in (src01,src02):
 p=read(dest/(n.name+'.json'));screens=d/'offline'/n.name
 for a in range(0,len(p['items']),36):
  items=p['items'][a:a+36];paths=[root/i['image'] for i in items];tag='board_'+n.name+str(a)
  grid(paths,tag,230,134,6);files.append(d/(tag+'.jpg'))
 for m in p['chapters']:
  words.append(m['title']+'\n'+' '.join(v['who']+'：'+v['text'] for v in p['cues'] if v['chapter']==m['id']))
 for k in (['final1','final2','late'] if n==src01 else ['episode2']):
  subset=[v for v in p['cues'] if (k=='final1'and v['chapter']=='s1')or(k=='final2'and v['chapter']=='s2')or(k=='late'and v['chapter']not in ('s1','s2'))or k=='episode2']
  a=read(d/'transcripts'/(k+'.json'))['actual_transcription']['text'].replace('500','五百')
  b=''.join(v['text']for v in subset)
  a,b=[re.sub('[^\u4e00-\u9fa5]','',s)for s in (a,b)]
  compare=SequenceMatcher(None,a,b,autojunk=False)
  diffs=[(a[i:j],b[l:r])for op,i,j,l,r in compare.get_opcodes()if op!='equal']
  report[k]=dict(ratio=compare.ratio(),actual_expected=diffs,cues=len(subset))
  print(k,compare.ratio(),flush=True)
save(d/'speech_test.json',report)
ask('inn_two_episodes_v1','作为本次唯一独立分镜观众，按顺序审前两集的图文叙事，只看我给的图和对白。每集分为三张拼图，顺序为第一集93张主图、第二集77张主图，每行从左到右。已拍第一、二场，其他场为走位草稿，不对定妆和口型做判断。检查能否跟上人物动机、跨场接戏、故事线索，写明有无使人看不懂的硬伤，以通过或不通过起头，200字内。不调用任何工具，不声称听过声音。\n'+'\n'.join(words),files)
