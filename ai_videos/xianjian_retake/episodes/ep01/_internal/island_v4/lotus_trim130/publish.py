from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lotus_take128'))
from units import *
import copy
U=I/'lotus_trim130'
N=E/'previews/ep03_lotus_lab129'
O=E/'previews/ep03_lotus_take128'
T=E/'previews/ep03_lotus_take130'
B=E/'previews/ep03_lotus_lab130'
d=read(O/'preview.json');old=Path(d['video'])
assert sha(old)==d['sha256']==read(W/'cutB/cut.json')['sha']
def run(cmd):
 sp.run(['ffmpeg','-y','-nostdin','-loglevel','error']+list(map(str,cmd)),check=True)
import re, shutil
def url(p,ver):return '/episode-preview?path='+p.as_posix()+'&v='+ver
def put(p,q):
 q.parent.mkdir(exist_ok=True,parents=True)
 if not q.exists():shutil.copyfile(p,q)
 assert sha(p)==sha(q)
# The preview motion already shows hands-free running. Preserve this camera and rebuild its shot direction.
prev=read(N/'preview.json')
j=B/'_internal';j.mkdir(exist_ok=True,parents=True)
m=j/'M002'
ids=prev['seedance']['groups']
g=ids[1];s=g['shots'][0]
assert g['id']=='M002' and s['staging']['key']=='s33_st17'
g['title']='S33 · st17 · 循声出林'
event='听见水声，沿林道跑向堤口'
action='他循声望向林口的亮处，直起身便跑。双手空着，随步伐自然摆动。长刀始终完整入鞘，随腰带固定在左腰。'
where='全景，39mm，俯拍8.3°。'+event
s['staging'].update(positions=where,changes={'少年':event})
s['text']=where+'。'+action
item=prev['items'][1]
item.update(title=g['title'],detail=action,note=where)
for r in g['inputs']:
 p=Path(r['path']);new=m/'upload'/p.name
 put(p,new);r.update(path=new.as_posix())
pt=m/'prompt.txt'
pt.write_bytes(('\n'.join([g['prefix'],s['text'],g['suffix']])).encode('utf8'))
g.update(promptPath=pt.as_posix(),promptSha256=sha(pt))
stage=read(I/'lotus_lab129/continuity.json')
stage[1]['event']=event
assert all(x['start']['blade']==x['end']['blade']=='左腰' for x in stage[:4])
write(j/'continuity.json',stage)
c=read(N/'_internal/calibration.json')
c['shots'][1]['event']=event
c.update(continuity=sha(j/'continuity.json'),predecessor=sha(N/'_internal/calibration.json'))
put(N/'_internal/appearance.json',j/'appearance.json')
write(j/'calibration.json',c)
for z in ids:
 for a in [z,*z.get('alternatives',[])]:
  a['space'].update(calibration=(j/'calibration.json').as_posix(),calibrationSha256=sha(j/'calibration.json'))
prev['title']='第 3 集 · 荷叶水阵 · 循声出林'
prev['tagline']='80 镜拍摄预演 · 出林时双手自然摆动，佩刀始终在左腰鞘内。'
prev['editVersion']=hashlib.sha256((g['promptSha256']+prev['sha256']).encode()).hexdigest()[:12]
for link in prev['navigation']:
 link['href']=link['href'].replace(url(N,read(N/'preview.json')['editVersion']),url(B,prev['editVersion']))
for term in ['收刀','收回左腰','拔刀','拔剑','收剑']:
 assert term not in json.dumps([item,g,c['shots'][1],stage[1]],ensure_ascii=False)
(B/'preview.json').write_bytes(json.dumps(prev,ensure_ascii=False,separators=(',',':')).encode('utf8'))
print('new direction',url(B,prev['editVersion']),flush=True)
proof=read(U/'proof.json')
assert proof['framesIdentical']==4170 and proof['cut']==sha(U/'cut.mp4')
dg=proof['cut'];ver=dg[:12];v=T/('film_'+ver+'.mp4')
put(U/'cut.mp4',v)
cut=copy.deepcopy(d)
out=cut['items'];removed=out.pop(1)
assert removed['key']=='s33_st17'
for r in out[1:]:
 for f in ['t','end']: r[f]=(round(r[f]*24)-40)/24
for ch in cut['chapters'][1:]: ch['t']=(round(ch['t']*24)-40)/24
gs=cut['seedance']['groups']
assert gs[0]['id']=='S33-G06' and len(gs[0]['shots'])==2
# Archive full text with the used clip, including unused original instructions.
gs[0]['title']='确认林中安全 · 仅保留原拍前段'
gs[0]['shots'][0]['text']+='\n'+gs[0]['shots'].pop()['text']
for group in gs[1:]:
 for shot in group['shots']:shot['item']-=1
cut['seedance']['cutSha256']=dg
cut.update(title='第 3 集 · 荷叶水阵 · 一格白光',tagline='Seedance 2.5 · 720p · 76 镜 · 出林修订版',editVersion=ver,sha256=dg,video=v.as_posix(),duration=4170/24)
cut['notes'][0]['items'][0]='从出林至仙灵洞天，共 76 段。保留上版 21 段新拍和 55 段早期原拍。'
cut['notes'][0]['items'][-1]='S33 ST16 直切 ST21。资料模式保留原拍指令，S33-G06 后半段已从剪辑移除。'
cut['navigation']=[dict(label='修订后的拍摄指令',href=url(B,prev['editVersion'])+'&view=seedance&scene=s33&shot=st17'),dict(label='对照上一版',href=url(O,d['editVersion']))]
assert all(a['end']==b['t'] for a,b in zip(out,out[1:])) and out[-1]['end']==cut['duration']
assert [x['key']for x in out]==[x['key']for x in d['items'] if x['key']!='s33_st17']
assert all(x['key']!='s33_st17'for x in out)
assert len(out)==76 and out[1]['key']=='s33_st21' and out[1]['t']==4
for orig,r in zip(d['seedance']['groups'],gs):
 assert orig['inputs']==r['inputs']
 assert '\n'.join([r['prefix'],*[s['text']for s in r['shots']],r['suffix']]).encode()==Path(r['promptPath']).read_bytes()
write(T/'preview.json',cut)
links={i:'http://127.0.0.1:8766'+url(f,data['editVersion']) for i,f,data in [('film',T,cut),('pending',B,prev)]}
write(U/'urls.json',links);print(links)