"""独立保留同期对白版与审片附件。对回每句首字，复制同一次白模的引用，不改先前挂载。"""
from boardSound import *
from copy import deepcopy
import re
def step(id,tag,root,q,lines,notes,stamp,history):
 group=deepcopy(id)
 shot=group['shots'][0];body=shot['text'];now=q['sid'];key=q['key']
 assert q['n']==shot['item']and group['title'].startswith(key)
 base=R/group['promptPath'];assert sha(base)==group['promptSha256']
 assert base.read_text('utf8')=='\n'.join((group['prefix'],body,group['suffix']))
 if key in notes:
  left,updated=notes[key]
  if left!=updated:
   assert left in body,(now,left)
   body=body.replace(left,updated)
 keys=[v for v in lines if v['sid']==now]
 assert len(q['cues'])==len(keys)
 for n,(st,spoke) in enumerate(zip(keys,q['cues'])):
  old=history[st['id']];assert st['text']==spoke[1]
  who=old['speaker']+('（画外）'if str(old['who'])not in q['actors']else'')
  # Labels and order are validated when changing the line.
  def quote(secs,words):return f'{secs:.2f}秒起，{who}说“{words}”'
  before=quote((old['enter']-q['frame'])/24,old['words'])
  assert before in body,(now,before,body)
  body=body.replace(before,quote(max(0.,(st['inF']-q['frame'])/24),st['text']))
 assert body.count('秒起，')==len(keys)
 shot['text']=body
 dst=root/group['id'];up=dst/'upload';up.mkdir(parents=True,exist_ok=True)
 linked=[]
 for x in group['inputs']:
  p=R/x['path'];h=x['sha256'];v=up/p.name
  assert p.parent.name=='upload' and sha(p)==h
  if not v.exists():os.link(p,v)
  assert p.stat().st_size==v.stat().st_size==x['bytes']
  x['path']=rel(v)
  linked.append(dict(tag=x['tag'],src=rel(p),source_sha256=h,file=rel(v)))
 msg='\n'.join((group['prefix'],body,group['suffix']))
 target=dst/'prompt.txt'
 if target.is_file():assert msg==target.read_text('utf8')
 else:write(target,msg)
 group['promptPath']=rel(target);group['promptSha256']=sha(target)
 ref=get(base.with_name('reference_sources.json'))
 ref.update(timing=stamp,sourcePlan=rel(base),sourceRefs=linked,lines=[dict(id=x['id'],first=x['inF'],last=x['outF'],input=x['source'])for x in keys])
 dump(dst/'reference_sources.json',ref)
 return group
def rebuild(items,source,tag):
 st=C/'studio4/stamps.json';stamp=sha(st);speech=get(st);prev={x['id']:x for x in get(V/'voices.json')}
 groups=[];changes={};seq=get(V/'timelineH.json');info={}
 present=dict(l.split(' ',1)for l in (V/'actionM.notes').read_text('utf8').strip().splitlines())
 updated={'b06','b08','d13','e27','e29'} if tag=='G'else set()
 for item,q in zip(items,seq,strict=True):
  assert item['key']==q['key']
  if q['sid'] in updated:
   changes[item['key']]=item['detail'],present[q['sid']]
   item['detail']=present[q['sid']]
  item['subtitle']=q['text']
 for q,g in zip(seq,source,strict=True):
  groups.append(step(g,tag,V/('ref'+tag),q,speech,changes,stamp,prev))
  if len(groups)%25==0:print('重新对时',len(groups),flush=True)
 assert len(groups)==len(seq)==215
 dest=V/('inputs'+tag+'.json')
 if dest.exists():assert get(dest)==groups
 else:dump(dest,groups)
 dump(V/('items'+tag+'.json'),items)
 print('镜数',len(groups),'拟用文件',sum(len(g['inputs'])for g in groups),'按实际对白',sum(r['shots'][0]['text'].count('秒起，')for r in groups),flush=True)
def landing():
 packet=get(qc/'board-F-index.json')
 voices=music()
 proof=get(qc/'board-G-pair.json')
 assert proof['sources'][0]['sha256']==get(qc/'board-G-reel.json')['record']['sha256']
 for a,p in zip(proof['sources']+[proof['result']],['board.mp4','white.mp4','pair.mp4']):
  assert a['sha256']==sha(home/p) and a['file']==rel(home/p)and a['frames']==total
 v=proof['sources'][0]['sha256'];target=home/'preview.json'
 navigation=[dict(label=t,href='/episode-preview?path='+rel(p)+tail)for t,p,tail in [('配音故事板',home,''),('白模',home,'&view=geometry'),('旧版',P/'board_v3','')]]
 data=get(V/'inputsG.json');items=get(V/'itemsG.json')
 packet.update(video=rel(home/'board.mp4'),sha256=v,tagline='12 分 31 秒　215 张独立高清剧照，13 个角色的 207 句对白均已合入。',eyebrow='第一集　/　有声故事板',version='v3G',items=items,navigation=navigation,pairedPreview=dict(path=rel(home/'pair.mp4'),sha256=proof['result']['sha256'],cutSha256=v),notes=[dict(title='第一集 · 风雪惊变',items=['31 场 215 镜。有声审看版，尚未锁片。','SeedAudio 1.5 配音。原语速，保留对白的呼吸和停顿。','白模用来对照站位和机位，保留上一版的走位，部分表演与本轮对白未合。故事板与三维分别创作。','可逐镜核对提示词和拟用原件。未上传，未提交 Seedance。'])])
 packet['seedance'].update(cutSha256=v,groups=data)
 output=json.dumps(packet,ensure_ascii=False,separators=(',',':')).encode('utf8')
 assert len(output)<1048576
 if target.is_file():assert get(target)==packet
 else:
  tmp=target.with_suffix('.json.making');tmp.write_bytes(output);assert get(tmp)==packet;tmp.rename(target)
 print('页面',len(output),sha(target))
if __name__=='__main__':
 if 'prepare'in sys.argv:rebuild(get(qc/'board-F-index.json')['items'],get(V/'inputsF.json'),'G')
 if 'link'in sys.argv:landing()
