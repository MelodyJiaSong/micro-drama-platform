from breezerefs import *
from breezeqc import norm
from difflib import SequenceMatcher
import re,datetime
from common_s import save
from concurrent.futures import ThreadPoolExecutor
cut=T/'assembly';cut.mkdir(exist_ok=True)
master=rd(whole/'preview.json')
plan=rd(T/'timing.json')
positions=plan['groups'];sequence=plan['edit']
verify=rd(T/'check.json')
clips=cut/'clips';clips.mkdir(exist_ok=True)
def notes():
 return rd(cut/'decisions.json')if (cut/'decisions.json').exists()else {}
def stored(key):
 f=T/'ledger'/(key+'.json')
 return f.is_file()and rd(f)['status']=='stored'
def getsource(key):
 row=rd(T/'ledger'/(key+'.json'))
 assert row['status']=='stored'and row['prompt']==verify['packs'][key]['prompt']
 f=R/row['path'];assert sha(f)==row['sha'] and '/renders/'in rel(f) and f.suffix=='.mp4'
 return f
def transcript(key):
 f=T/'checks'/key/'state.json'
 if not f.exists():return []
 z=rd(f)
 if not(z.get('asr')and z.get('expected')):return []
 words=rd(z['asr'])['actual_transcription']['words']
 w=[(t,a['start'],a['end'])for a in words for t in norm(a['text'])]
 goal=''.join(norm(x[2])for x in z['expected'])
 match=SequenceMatcher(None,goal,''.join(char[0]for char in w),autojunk=False)
 ids={x.a+i:x.b+i for x in match.get_matching_blocks()for i in range(x.size)}
 pieces=[];ix=0
 for at,who,txt in z['expected']:
  n=len(norm(txt));js=[ids[k]for k in range(ix,ix+n)if k in ids]
  if js:pieces.append([w[js[0]][1],w[js[-1]][2],who,txt,round(len(js)/n,3)])
  ix+=n
 return pieces
def window(k):
 q=positions[k];cfg=notes().get(k,{})
 n=q['duration']*24;m=q['last']-q['first'];extra=n-m
 first=round(extra*.37) if k.startswith('ep1_s27')else round(extra*.28) if q['scene']<32 or 34<=q['scene']<38 else 0
 spoken=transcript(k)
 if spoken:
  first=min(extra,max(first,math.ceil(spoken[-1][1]*24+4)-m))
  first=max(0,min(first,int(spoken[0][0]*24)-3))
 if 'in'in cfg:first=cfg['in']
 parts=cfg.get('ranges',[[first,first+m]])
 assert sum(b-a for a,b in parts)==m and all(0<=a<b<=n for a,b in parts)
 return parts
def speech(k):
 q=positions[k];text=(pack(k)/'prompt.txt').read_text('utf8')
 actual=transcript(k);expected=re.findall(r'约([0-9.]+)秒 ([^：\n]+)：([^\n]+)',text)
 if notes().get(k,{}).get('lines'):return notes()[k]['lines']
 ans=[];ranges=window(k)
 ts=[n for a,b in ranges for n in range(a,b)]
 for j,(start,who,line) in enumerate(expected):
  s=float(start);e=min(float(expected[j+1][0])-.14 if j+1<len(expected)else q['duration']-.08,s+max(1.1,len(norm(line))*.24))
  rec=next((x for x in actual if x[2:4]==[who,line] and x[4]>.57),None)
  if rec:s,e=rec[0:2]
  where=[i for i,n in enumerate(ts)if s*24-.8<=n<=e*24+1]
  if where:ans.append([where[0]/24,(where[-1]+1)/24,line])
 return ans
def render(k):
 f=getsource(k);q=positions[k];n=q['last']-q['first'];cfg=notes().get(k,{})
 parts=window(k);p=clips/(k+'.mp4')
 data=dict(path=rel(f),sha=sha(f),ranges=parts,grade=cfg.get('filter',''),frames=n)
 layers=[]
 for dest,count,source,start,fx in cfg.get('covers',[]):
  assert dest>=0 and count>0 and dest+count<=n
  if source=='forks':f1=cut/'forks.mp4';assert sha(f1)==rd(cut/'storm.json')['delta']
  elif source=='sickbed':f1=R/sequence[0]['keep']['path']
  elif source.startswith('past'):f1=R/rd(I/'qc'/('ep1_s'+source[4:])/'state.json')['path']
  else:f1=getsource('ep1_s'+source)
  assert f1.is_file() and ('/renders/'in rel(f1) or source=='forks')
  layers.append([dest,count,rel(f1),start,fx,sha(f1)])
 data.update(layers=layers,post=cfg.get('post',''))
 meta=p.with_suffix('.json')
 if meta.exists() and p.exists() and rd(meta)==data and int(info(p)[0]['nb_frames'])==n:return
 command=['-threads',3,'-i',f]
 vf='[0:v]fps=24,setpts=PTS-STARTPTS,scale=1280:720,setsar=1,tpad=stop_mode=clone:stop_duration=0.05'
 if len(parts)>1:
  vf+=',split='+str(len(parts))+''.join(f'[x{j}]'for j in range(len(parts)))+';'
  vf+=';'.join(f'[x{j}]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[y{j}]'for j,(a,b)in enumerate(parts))
  vf+=';'+''.join(f'[y{j}]'for j in range(len(parts)))+'concat=n='+str(len(parts))+':v=1:a=0'
 else:
  a,b=parts[0];vf+=f',trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS'
 if data['grade']:vf+=','+data['grade']
 for j,(dest,count,path,start,fx,digest)in enumerate(layers,1):
  command+=['-threads',2,'-i',R/path]
  vf+=f',settb=1/24,setpts=N[base{j}];[{j}:v]fps=24,trim=start_frame={start}:end_frame={start+count},setpts=PTS-STARTPTS,'
  if fx:vf+=fx+','
  vf+=f'scale=1280:720,format=yuv420p,setsar=1,settb=1/24,setpts=N+{dest}[strip{j}];'
  vf+=f"[base{j}][strip{j}]overlay=eof_action=pass:repeatlast=0:enable='between(n,{dest},{dest+count-1})'"
 if data['post']:vf+=','+data['post']
 vf+=',format=yuv420p[v]'
 tmp=p.with_suffix('.next.mp4')
 run([*command,'-an','-filter_complex',vf,'-map','[v]','-frames:v',n,'-c:v','libx264','-threads',4,'-g',36,'-pix_fmt','yuv420p','-crf',13,'-preset','veryfast',tmp])
 assert int(info(tmp)[0]['nb_frames'])==n
 tmp.replace(p);save(meta,data)
 print('trim',k,n,parts,flush=True)
def arrange(batch):
 with ThreadPoolExecutor(max_workers=2) as ex:list(ex.map(render,batch))
def sources():
 have=[(z['start'],z['stop'],R/z['path'])for z in rd(T/'head/stems.json')['chunks']]
 for k,q in positions.items():have.append((q['first'],q['last'],clips/(k+'.mp4')))
 have.sort();end=0
 for a,b,p in have:
  assert a==end and p.exists()and int(info(p)[0]['nb_frames'])==b-a,(a,end,p)
  end=b
 assert end==17594
 return have
if __name__=='__main__':
 arrange([k for k in keys if stored(k)and (T/'checks'/k/'state.json').exists()])
